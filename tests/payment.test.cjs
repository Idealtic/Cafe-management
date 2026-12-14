const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const vm = require('node:vm');
const { setImmediate } = require('node:timers/promises');

const template = readFileSync(join(__dirname, '../demo/presentation/templates/scr04_payment.html'), 'utf8');
const script = template.split('<script>')[1].split('</script>')[0]
  .replace(/{{[^}]*}}/g, 'null');

function element() {
  return {
    style: {}, value: '', children: [],
    set innerHTML(value) { this.children = []; },
    appendChild(child) { this.children.push(child); }
  };
}

test('VietQR dùng báo giá của đơn hiện tại và chuyển tiền mặt không tự điền số thực thu', async () => {
  const dom = {};
  const get = id => dom[id] ??= element();
  const calls = [];
  let qrCounter = 0;
  let currentVersion = 5;
  const unpaid = [1, 2].map(order_id => ({
    order_id, version: order_id + 3, order_code: 'ORDER-' + order_id, subtotal_amount: 60000 * order_id,
    final_amount: 2000, customer_code: 'MEMBER', customer_name: 'Khách', customer_points: 30
  }));
  async function fetch(url, options = {}) {
    let status = 200, data = [];
    const payload = options.body ? JSON.parse(options.body) : undefined;
    calls.push({ url, payload });
    if (url === '/api/orders/unpaid') {
      data = unpaid;
    } else if (url === '/api/payments/promotions') {
      data = [{ voucher_code: 'TEST', name: 'Voucher' }];
    } else if (url === '/api/payments/quote') {
      if (payload.order_id === 2 && payload.version !== currentVersion) {
        status = 409;
        data = { error: 'ORDER_VERSION_CONFLICT' };
      } else {
        data = { final_amount: payload.order_id * 60000 - (payload.voucher_code ? 10000 : 0) - payload.redeem_points * 1000 };
      }
    } else if (url.endsWith('/mock-callback')) {
      status = 409;
      data = { error: 'INSUFFICIENT_STOCK' };
    } else if (url === '/api/payments/checkout') {
      if (payload.method === 'VIETQR') {
        data = { payment_status: 'PENDING', final_amount: 47000, qr_payload: 'Mã', gateway_ref: 'QR-' + ++qrCounter };
      } else {
        data = { payment_status: 'PAID', order_code: 'ORDER-1', final_amount: 47000, change: 0, points_earned: 4 };
      }
    }
    return { ok: status === 200, status, json: async () => data };
  }

  vm.runInNewContext(script, { document: { getElementById: get, createElement: element }, fetch });
  await setImmediate();
  get('unpaidList').children[0].onclick();
  await setImmediate();
  assert.equal(get('cashReceived').value, '');
  assert.match(get('quoteAmount').textContent, /60\.000/);

  get('voucherCode').value = 'TEST';
  get('voucherCode').onchange();
  get('redeemPoints').value = '3';
  get('redeemPoints').oninput();
  get('payMethod').value = 'VIETQR';
  get('payMethod').onchange();
  await get('btnCheckout').onclick();
  assert.match(get('qrPayload').textContent, /QR-1/);
  await get('btnMockCallback').onclick();
  assert.equal(get('qrBox').style.display, 'none');
  await get('btnCheckout').onclick();
  assert.match(get('qrPayload').textContent, /QR-2/);

  get('payMethod').value = 'CASH';
  get('payMethod').onchange();
  await setImmediate();
  assert.match(get('quoteAmount').textContent, /47\.000/);
  assert.equal(get('cashReceived').value, '');
  const before = calls.filter(c => c.url === '/api/payments/checkout').length;
  await get('btnCheckout').onclick();
  assert.equal(calls.filter(c => c.url === '/api/payments/checkout').length, before);
  get('cashReceived').value = '47000';
  await get('btnCheckout').onclick();
  const cash = calls.findLast(c => c.url === '/api/payments/checkout').payload;
  assert.deepEqual(cash, { order_id: 1, version: 4, method: 'CASH', cash_received: 47000,
    voucher_code: 'TEST', redeem_points: 3, simulate_timeout: false });

  get('unpaidList').children[1].onclick();
  await setImmediate();
  assert.equal(get('voucherCode').value, '');
  assert.equal(get('redeemPoints').value, 0);
  assert.equal(get('cashReceived').value, '');
  assert.match(get('quoteAmount').textContent, /120\.000/);

  currentVersion++;
  unpaid[1] = { ...unpaid[1], version: currentVersion, customer_name: 'Khách mới' };
  get('payMethod').onchange();
  await setImmediate();
  assert.equal(get('checkoutForm').style.display, 'none');
  assert.match(get('payMsg').textContent, /Chọn lại đơn/);
  get('unpaidList').children[1].onclick();
  await setImmediate();
  assert.match(get('quoteAmount').textContent, /120\.000/);
  assert.equal(calls.findLast(c => c.url === '/api/payments/quote').payload.version, currentVersion);
});
