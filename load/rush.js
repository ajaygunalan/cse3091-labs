// Diwali rush: up to 500 virtual shoppers browse and order for about 1 minute.
//
//   k6 run load/rush.js                                   # against http://localhost:8080
//   k6 run -e BASE_URL=http://localhost:8000 load/rush.js # against another address
//
// Lab-safe: it only hits your own shop, and every shopper pauses between clicks.
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8080';
const CITIES = ['Chennai', 'Bengaluru', 'Mumbai', 'Delhi', 'Kolkata', 'Hyderabad'];

export const options = {
  stages: [
    { duration: '10s', target: 100 }, // the evening crowd arrives
    { duration: '20s', target: 500 }, // Diwali rush
    { duration: '20s', target: 500 }, // hold the peak
    { duration: '10s', target: 0 },   // everyone goes home
  ],
  // Our service-level goal: 95% of pages within 0.5 s, under 1% errors.
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
  summaryTrendStats: ['avg', 'med', 'p(95)', 'max'],
};

export default function () {
  const menu = http.get(`${BASE_URL}/`);
  check(menu, { 'menu loads': (r) => r.status === 200 });
  sleep(0.5 + Math.random() * 0.5); // a shopper glances at the menu

  // About 3 in 10 shoppers place an order.
  if (Math.random() < 0.3) {
    const order = http.post(`${BASE_URL}/order`, {
      customer: `shopper-${__VU}`,
      city: CITIES[__VU % CITIES.length],
      product_id: String(1 + Math.floor(Math.random() * 8)),
      quantity: '1',
    });
    check(order, { 'order placed': (r) => r.status === 200 });
    sleep(0.5);
  }
}
