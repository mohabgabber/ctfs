from html import escape

from django.db import connection
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.http import require_GET


PAGE_STYLE = """
body{font-family:system-ui,sans-serif;max-width:850px;margin:3rem auto;padding:0 1rem;background:#f5f7fa;color:#17202a}
main{background:white;border:1px solid #d9e1e8;border-radius:12px;padding:2rem;box-shadow:0 8px 30px #1b263122}
input,button{font:inherit;padding:.65rem;border:1px solid #9ca9b5;border-radius:6px}button{background:#16324f;color:white}
code{background:#edf2f7;padding:.15rem .35rem;border-radius:4px}.muted{color:#5d6d7e}
"""


def page(title: str, body: str) -> HttpResponse:
    return HttpResponse(
        f"<!doctype html><html><head><meta charset='utf-8'><title>{escape(title)}</title>"
        f"<style>{PAGE_STYLE}</style></head><body><main><h1>{escape(title)}</h1>{body}</main></body></html>"
    )


@require_GET
def home(request: HttpRequest) -> HttpResponse:
    body = """
    <p>Internal purchasing portal for Northstar Training Supplies.</p>
    <h2>Product search</h2>
    <form action="/api/products" method="get">
      <input name="search" placeholder="Search the catalogue">
      <button type="submit">Search</button>
    </form>
    <h2>Your account</h2>
    <p>Signed in as <code>student</code>. <a href="/invoice/1001">View your latest invoice</a>.</p>
    <p class="muted">Training data only. No real customer information is present.</p>
    """
    response = page("Northstar Purchasing", body)
    response.set_cookie("lab_user", "student", httponly=True, samesite="Lax")
    return response


@require_GET
def health(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"status": "ok"})


@require_GET
def product_search(request: HttpRequest) -> JsonResponse:
    search = request.GET.get("search", "")

    # INTENDED VULNERABILITY 1: SQL injection for this educational lab.
    # Blue teams should replace this interpolation with a parameterized query.
    query = (
        "SELECT sku, name, price::text FROM products "
        f"WHERE name ILIKE '%{search}%' ORDER BY id"
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()
    except Exception:
        return JsonResponse({"error": "Search could not be completed."}, status=400)

    return JsonResponse(
        {"results": [{"sku": row[0], "name": row[1], "price": row[2]} for row in rows]}
    )


@require_GET
def invoice(request: HttpRequest, invoice_id: int) -> HttpResponse:
    current_user = request.COOKIES.get("lab_user", "student")
    with connection.cursor() as cursor:
        # INTENDED VULNERABILITY 2: object ownership is not included in the query.
        cursor.execute(
            "SELECT id, owner_name, title, total::text, note FROM invoices WHERE id = %s",
            [invoice_id],
        )
        row = cursor.fetchone()

    if row is None:
        response = page("Invoice not found", "<p>No invoice exists with that number.</p>")
        response.status_code = 404
        return response

    body = (
        f"<p>Viewing as <code>{escape(current_user)}</code></p>"
        f"<dl><dt>Invoice</dt><dd>{row[0]}</dd><dt>Owner</dt><dd>{escape(row[1])}</dd>"
        f"<dt>Description</dt><dd>{escape(row[2])}</dd><dt>Total</dt><dd>{escape(row[3])}</dd>"
        f"<dt>Note</dt><dd>{escape(row[4])}</dd></dl><p><a href='/'>Return</a></p>"
    )
    return page(f"Invoice {row[0]}", body)
