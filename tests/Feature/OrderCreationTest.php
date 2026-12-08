<?php

use App\Models\Customer;
use App\Models\Order;
use App\Models\Payment;
use App\Models\Product;
use App\Models\User;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Storage;

beforeEach(function () {
    $this->admin = User::factory()->create(['role' => 'admin']);
    $this->product = Product::create([
        'name' => 'Produk pengujian',
        'material' => 'Katun',
        'stock_source' => 'mandiri',
        'base_price' => 20000,
    ]);
    $this->design = fn () => UploadedFile::fake()->createWithContent(
        'referensi.png',
        base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jv38AAAAASUVORK5CYII='),
    );
    $this->order = [
        'customer_mode' => 'new',
        'new_customer_name' => 'Pelanggan pengujian',
        'new_whatsapp_number' => '000000000',
        'product_id' => $this->product->id,
        'size' => 'L',
        'color' => 'Hitam',
        'quantity' => 10,
        'dp_amount' => 100000,
        'payment_method' => 'tunai',
    ];
});

it('rejects a below-minimum deposit without storing order data or a design', function () {
    Storage::fake('public');
    $payload = array_replace($this->order, [
        'dp_amount' => 99999,
        'design_file' => ($this->design)(),
    ]);

    $this->actingAs($this->admin)
        ->from(route('orders.create'))
        ->post(route('orders.store'), $payload)
        ->assertRedirect(route('orders.create'))
        ->assertSessionHasErrors('dp_amount')
        ->assertSessionHasInput('customer_mode', 'new')
        ->assertSessionHasInput('new_customer_name', $payload['new_customer_name']);

    $this->assertDatabaseCount('customers', 0);
    $this->assertDatabaseCount('orders', 0);
    $this->assertDatabaseCount('payments', 0);
    expect(Storage::disk('public')->allFiles())->toBeEmpty();
});

it('stores the new customer, order and payment at exactly fifty percent', function () {
    $this->actingAs($this->admin)
        ->post(route('orders.store'), $this->order)
        ->assertRedirect(route('orders.index'))
        ->assertSessionHasNoErrors();

    $customer = Customer::sole();
    $order = Order::sole();
    expect($customer->name)->toBe($this->order['new_customer_name']);
    $this->assertDatabaseHas('orders', [
        'id' => $order->id,
        'customer_id' => $customer->id,
        'total_price' => 200000,
        'payment_status' => 'dp_50',
    ]);
    $this->assertDatabaseHas('payments', [
        'order_id' => $order->id,
        'amount' => 100000,
        'payment_method' => 'tunai',
    ]);
});

it('rolls back the new customer and order if creating the payment fails', function () {
    Storage::fake('public');
    Payment::creating(fn () => throw new RuntimeException('Simulasi gagal mencatat pembayaran'));
    $payload = array_replace($this->order, [
        'design_file' => ($this->design)(),
    ]);

    $this->actingAs($this->admin)
        ->post(route('orders.store'), $payload)
        ->assertInternalServerError();

    $this->assertDatabaseCount('customers', 0);
    $this->assertDatabaseCount('orders', 0);
    $this->assertDatabaseCount('payments', 0);
    expect(Storage::disk('public')->allFiles())->toBeEmpty();
});
