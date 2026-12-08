<?php

beforeEach(function () {
    config(['cors.allowed_origins' => ['http://localhost:5173', 'http://127.0.0.1:5173']]);
});

it('serves a minimal public health response', function () {
    $this->getJson('/api/health')->assertOk()->assertExactJson(['status' => 'ok']);
});

it('allows preflight and requests from the configured Vite origin', function () {
    $headers = ['Origin' => 'http://localhost:5173'];

    $this->options('/api/products', [], $headers + ['Access-Control-Request-Method' => 'GET'])
        ->assertNoContent()
        ->assertHeader('Access-Control-Allow-Origin', $headers['Origin']);

    $this->getJson('/api/health', $headers)
        ->assertOk()
        ->assertHeader('Access-Control-Allow-Origin', $headers['Origin'])
        ->assertHeaderMissing('Access-Control-Allow-Credentials');
});

it('omits CORS permission for origins outside the configured list', function () {
    $headers = ['Origin' => 'https://outside.example'];

    $this->options('/api/products', [], $headers + ['Access-Control-Request-Method' => 'GET'])
        ->assertNoContent()
        ->assertHeaderMissing('Access-Control-Allow-Origin');

    $this->getJson('/api/health', $headers)
        ->assertOk()
        ->assertHeaderMissing('Access-Control-Allow-Origin');
});

it('never matches an outside origin when one custom origin is configured', function () {
    config(['cors.allowed_origins' => ['https://catalog.example']]);

    $this->getJson('/api/health', ['Origin' => 'https://outside.example'])
        ->assertOk()
        ->assertHeader('Access-Control-Allow-Origin', 'https://catalog.example');
});
