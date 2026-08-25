<?php
declare(strict_types=1);

$message = '';
$link = '';
$uploadDirectory = __DIR__ . '/uploads';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['document'])) {
    $name = basename((string) $_FILES['document']['name']);
    $destination = $uploadDirectory . '/' . $name;

    // INTENDED VULNERABILITY 3: no allow-list, content validation, or execution separation.
    if ($name !== '' && move_uploaded_file($_FILES['document']['tmp_name'], $destination)) {
        $message = 'Document uploaded successfully.';
        $link = '/uploads/' . rawurlencode($name);
    } else {
        $message = 'Upload failed.';
    }
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Northstar Document Exchange</title>
  <style>
    body{font-family:system-ui,sans-serif;max-width:760px;margin:3rem auto;padding:0 1rem;background:#f5f7fa;color:#17202a}
    main{background:#fff;border:1px solid #d9e1e8;border-radius:12px;padding:2rem;box-shadow:0 8px 30px #1b263122}
    input,button{font:inherit;padding:.65rem}button{background:#16324f;color:white;border:0;border-radius:6px}
  </style>
</head>
<body><main>
  <h1>Document Exchange</h1>
  <p>Upload supporting documents for purchasing requests.</p>
  <?php if ($message !== ''): ?>
    <p><?= htmlspecialchars($message, ENT_QUOTES, 'UTF-8') ?></p>
  <?php endif; ?>
  <?php if ($link !== ''): ?>
    <p><a href="<?= htmlspecialchars($link, ENT_QUOTES, 'UTF-8') ?>">Open uploaded document</a></p>
  <?php endif; ?>
  <form method="post" enctype="multipart/form-data">
    <input type="file" name="document" required>
    <button type="submit">Upload</button>
  </form>
  <p><small>Training files only. Maximum size 2 MB.</small></p>
</main></body>
</html>
