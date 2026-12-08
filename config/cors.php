<?php

$defaultOrigins = env('APP_ENV') === 'local' ? 'http://localhost:5173,http://127.0.0.1:5173' : '';
$origins = explode(',', (string) env('CORS_ALLOWED_ORIGINS', $defaultOrigins));

return [
    'paths' => ['api/*'],
    'allowed_methods' => ['GET', 'HEAD', 'OPTIONS'],
    'allowed_origins' => array_values(array_filter(array_map('trim', $origins))),
    'allowed_origins_patterns' => [],
    'allowed_headers' => ['Accept', 'Content-Type'],
    'exposed_headers' => [],
    'max_age' => 0,
    'supports_credentials' => false,
];
