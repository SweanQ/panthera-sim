<!DOCTYPE html>
<html lang="{{ str_replace('_', '-', app()->getLocale()) }}">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <meta name="csrf-token" content="{{ csrf_token() }}">

        <title>{{ config('app.name', 'Laravel') }}</title>

        <!-- Fonts -->
        <link rel="preconnect" href="https://fonts.bunny.net">
        <link href="https://fonts.bunny.net/css?family=figtree:400,500,600&display=swap" rel="stylesheet" />

        <!-- Scripts -->
        @vite(['resources/css/app.css', 'resources/js/app.js'])
        <style>
            .guest-brand { display: flex; align-items: center; gap: 12px; }
            .guest-brand img { display: block; width: 48px; height: 48px; flex: none; object-fit: contain; }
            .guest-brand-name { color: #fff; font-size: 1.25rem; font-weight: 700; letter-spacing: 0.18em; white-space: nowrap; }
        </style>
    </head>
    <body class="font-sans text-zinc-100 antialiased">
        <div class="min-h-screen flex flex-col sm:justify-center items-center px-6 py-10 bg-zinc-950">
            <div class="mb-6">
                <a href="/" class="guest-brand" aria-label="Panthera">
                    <x-application-logo />
                    <span class="guest-brand-name">PANTHERA</span>
                </a>
            </div>

            <div class="w-full sm:max-w-md px-6 py-6 bg-zinc-900 border border-zinc-800 shadow-2xl overflow-hidden rounded-xl">
                {{ $slot }}
            </div>
        </div>
    </body>
</html>
