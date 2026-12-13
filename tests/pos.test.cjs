// Chạy logic màn hình POS với DOM và phản hồi API giả lập.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const vm = require('node:vm');
const { webcrypto } = require('node:crypto');
const { setImmediate } = require('node:timers/promises');

const template = readFileSync(join(__dirname, '../demo/presentation/templates/scr02_pos.html'), 'utf8');
const script = template.split('<script>')[1].split('</script>')[0];

function element() {
  return {
    style: {}, value: '', children: [],
    set innerHTML(value) { this.children = []; },
    querySelectorAll() { return []; },
    appendChild(child) { this.children.push(child); }
  };
}

async function setup() {
  const dom = {};
  const get = id => dom[id] ??= element();
  const requests = [];
  const product = { category_id: 1, product_id: 1, name: 'Coffee', is_available: true, base_price: 20000, sizes: ['S'] };
  async function fetch(url, options = {}) {
    let data;
    if (url.endsWith('/menu')) {
      data = { categories: [{ category_id: 1 }], products: [product], toppings: [], size_surcharge: { S: 0 } };
    } else if (url.endsWith('/tables')) {
      data = [];
    } else if (url.includes('/customers?')) {
      data = { customer_id: 2, customer_code: 'C02', full_name: 'Bob' };
    } else if (url === '/api/orders') {
      requests.push(JSON.parse(options.body));
      if (requests.length === 1) throw Error('Dropped response');
      data = { order_id: 5, order_code: 'TEST', version: 1, subtotal_amount: 20000 };
    } else if (url.endsWith('/items')) {
      assert.equal(JSON.parse(options.body).version, 1);
      return { ok: false, status: 409, json: async () => ({ error: 'ORDER_VERSION_CONFLICT' }) };
    } else if (url.endsWith('/orders/5')) {
      data = { customer_id: 1, customer_code: 'C00', version: 2,
        items: [{ ...product, quantity: 3, unit_price_at_order: 20000, toppings: [], size_code: 'S' }] };
    } else throw Error(url);
    return { ok: true, status: 200, json: async () => data };
  }
  vm.runInNewContext(script, {
    document: { getElementById: get, createElement: element }, fetch, crypto: webcrypto,
    setInterval() {}, confirm: () => true
  });
  await setImmediate();
  return { get, requests };
}

for (const delayed of [false, true]) {
  test('Đơn mang về mới dùng C00 khi kết quả tra cứu đến ' + (delayed ? 'muộn' : 'trước'), async () => {
    const { get, requests } = await setup();
    get('phone').value = 'member-test';
    const lookup = get('btnCust').onclick();
    if (!delayed) await lookup;
    get('btnTakeaway').onclick();
    await lookup;
    get('prods').children[0].onclick();
    await get('btnSave').onclick();
    assert.equal(requests[0].customer_id, 1);
  });
}

test('Bấm lưu liên tiếp, gửi lại khi mất phản hồi và tải lại đơn xung đột', async () => {
  const { get, requests } = await setup();
  get('btnTakeaway').onclick();
  get('prods').children[0].onclick();
  await Promise.all([get('btnSave').onclick(), get('btnSave').onclick()]);
  assert.equal(requests.length, 1);
  await get('btnSave').onclick();
  assert.ok(requests[0].request_id);
  assert.equal(requests[1].request_id, requests[0].request_id);
  get('prods').children[0].onclick();
  await get('btnSave').onclick();
  assert.equal(get('btnReloadOrder').hidden, false);
  await get('btnReloadOrder').onclick();
  assert.equal(get('btnReloadOrder').hidden, true);
  assert.equal(get('subtotal').textContent, '60.000');
});
