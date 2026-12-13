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

async function setup(overrides = {}) {
  const dom = {};
  const get = id => dom[id] ??= element();
  const requests = [];
  const product = { category_id: 1, product_id: 1, name: 'Coffee', is_available: true, base_price: 20000, sizes: ['S'] };
  async function fetch(url, options = {}) {
    if (overrides.fetch) {
      const result = await overrides.fetch(url, options);
      if (result !== undefined) return { ok: true, status: 200, json: async () => result };
    }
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
      data = { order_id: 5, order_type: 'TAKEAWAY', table_id: null, status: 'NEW', payment_status: 'UNPAID', customer_id: 1, customer_code: 'C00', version: 2,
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

test('Hủy đơn thành viên giữ vị trí bàn và đặt lại khách vãng lai', async () => {
  const source = { table_id: 1, table_code: 'T01', status: 'OCCUPIED',
    open_orders: [{ order_id: 5, status: 'NEW', payment_status: 'UNPAID' }] };
  const { get } = await setup({ fetch: async url => {
    if (url === '/api/tables') return [source];
    if (url === '/api/pos/orders/5') return { ...source.open_orders[0], order_type: 'DINE_IN', table_id: 1, customer_id: 2, customer_code: 'C02', customer_name: 'Bob', version: 8, items: [] };
    if (url.endsWith('/orders/5/cancel')) return {};
  } });
  await get('tables').children[0].onclick();
  assert.match(get('custInfo').textContent, /Bob/);
  get('cancelReason').value = 'Khách đổi ý';
  await get('cancelOk').onclick({ preventDefault() {} });
  assert.match(get('custInfo').textContent, /C00/);
  assert.match(get('cartTitle').textContent, /T01/);
  assert.equal(get('btnReloadOrder').hidden, true);
});

test('Chuyển bàn nạp đúng đơn đích và bỏ phản hồi đến sau khi chuyển sang Mang về', async () => {
  for (const delayed of [false, true]) {
    let completeTransfer;
    const transfer = new Promise(resolve => { completeTransfer = resolve; });
    const source = { table_id: 1, table_code: 'T01', status: 'OCCUPIED',
      open_orders: [{ order_id: 5, status: 'NEW', payment_status: 'UNPAID' }] };
    const target = { table_id: 2, table_code: 'T02', status: 'AVAILABLE', open_orders: [] };
    const { get } = await setup({ fetch: async url => {
      if (url === '/api/tables') return [source, target];
      if (url === '/api/pos/orders/5') return { ...source.open_orders[0], order_type: 'DINE_IN', table_id: 1, customer_id: 2, customer_code: 'C02', customer_name: 'Bob', version: 8, items: [] };
      if (url === '/api/pos/orders/6') return { ...target.open_orders[0], order_type: 'DINE_IN', table_id: 2, customer_id: 3, customer_code: 'C03', customer_name: 'Carol', version: 3, items: [] };
      if (url === '/api/tables/transfer') {
        await transfer;
        target.open_orders = [{ order_id: 6, status: 'NEW', payment_status: 'UNPAID' }];
        return {mode: 'MOVE'};
      }
    } });
    await get('tables').children[0].onclick();
    get('btnMove').onclick();
    const request = get('tables').children[1].onclick();
    if (delayed) get('btnTakeaway').onclick();
    completeTransfer();
    await request;
    assert.match(get('custInfo').textContent, delayed ? /C00/ : /Carol/);
    assert.match(get('cartTitle').textContent, delayed ? /Mang về/ : /T02/);
  }
});

test('Danh sách bàn cũ không gắn đơn đã chuyển bàn hoặc ghi một đơn mới', async () => {
  const changes = [];
  const draft = { order_id: 5, status: 'NEW', payment_status: 'UNPAID' };
  const source = { table_id: 1, table_code: 'T01', status: 'OCCUPIED', open_orders: [draft] };
  const target = { table_id: 2, table_code: 'T02', status: 'AVAILABLE', open_orders: [] };
  let reloads = 0;
  const { get, requests } = await setup({ fetch: async (url, options) => {
    if (url === '/api/tables') {
      reloads++;
      return reloads === 1 ? [source, target] : [
        {...source, open_orders: []}, {...target, open_orders: [draft]}
      ];
    }
    if (url === '/api/pos/orders/5') return {
      ...draft, order_type: 'DINE_IN', table_id: 2, version: 9,
      customer_id: 2, customer_code: 'C02', customer_name: 'Bob',
      items: [{ product_id: 1, name: 'Coffee', quantity: 1, unit_price_at_order: 20000, toppings: [], size_code: 'S' }]
    };
    if (url.endsWith('/items')) { changes.push(JSON.parse(options.body)); return {}; }
  } });
  await get('tables').children[0].onclick();
  assert.match(get('msg').textContent, /chọn lại/i);
  assert.match(get('custInfo').textContent, /C00/);
  assert.doesNotMatch(get('cartTitle').textContent, /đơn #5/);
  assert.equal(reloads, 2);
  get('prods').children[0].onclick();
  await get('btnSave').onclick();
  assert.deepEqual(changes, []);
  assert.deepEqual(requests, []);

  await get('tables').children[1].onclick();
  assert.match(get('cartTitle').textContent, /T02.*đơn #5/);
  assert.match(get('custInfo').textContent, /Bob/);
});
