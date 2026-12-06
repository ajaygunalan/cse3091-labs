// The 10:00:00 rush: 500 fans arrive in 2 seconds and fight for 500 seats.
//
//   k6 run load/rush.js                                   # against http://localhost:8080
//   k6 run -e BASE_URL=http://localhost:8000 load/rush.js # against another address
//
// Reset the sale before every run (all seats free again):
//   docker compose -f docker-compose.yml exec app python db.py reset
//
// 1 in 10 virtual users is a bot script: no pauses, always wants Gold, never stops.
// At the end it asks the app how many seats were sold twice. The answer must be 0.
// Lab-safe: it only hits your own app.
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Counter } from 'k6/metrics';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8080';
const JSON_HEADERS = { headers: { 'Content-Type': 'application/json' } };
const TIERS = ['Gold', 'Silver', 'Silver', 'Bronze', 'Bronze', 'Bronze'];

const ticketsBought = new Counter('tickets_bought');
const seatsSoldTwice = new Counter('seats_sold_twice');

// "Sold out" (409) and "limit reached" (429) are honest answers, not failures.
http.setResponseCallback(http.expectedStatuses(200, 409, 429));

export const options = {
  scenarios: {
    rush: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '2s', target: 500 },  // 10:00:00: everyone taps at once
        { duration: '28s', target: 500 }, // fans keep refreshing the seat map
        { duration: '5s', target: 0 },    // the sale is over
      ],
      gracefulRampDown: '5s',
    },
  },
  // Our goals: 95% of requests within 0.5 s, under 1% errors, and no seat sold twice.
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
    seats_sold_twice: ['count==0'],
  },
  summaryTrendStats: ['avg', 'med', 'p(95)', 'max'],
};

const isBot = () => __VU % 10 === 0;
let myTickets = 0; // each virtual user keeps its own count

export default function () {
  const buyer = isBot() ? `bot-${__VU}` : `fan-${__VU}`;

  const map = http.get(`${BASE_URL}/seats`);
  check(map, { 'seat map loads': (r) => r.status === 200 });

  // A fan wants up to 2 tickets; a bot wants as many as it can get.
  if (isBot() || myTickets < 2) {
    const tier = isBot() ? 'Gold' : TIERS[Math.floor(Math.random() * TIERS.length)];
    const hold = http.post(`${BASE_URL}/hold`, JSON.stringify({ buyer, tier }), JSON_HEADERS);
    if (hold.status === 200) {
      // Saved card: pay straight away.
      const seat = hold.json('seat');
      const buy = http.post(`${BASE_URL}/buy`, JSON.stringify({ buyer, seat }), JSON_HEADERS);
      if (buy.status === 200) {
        myTickets += 1;
        ticketsBought.add(1);
      }
    }
  }
  sleep(isBot() ? 0.1 : 1 + Math.random() * 2); // a fan stares at the map; a bot does not
}

export function teardown() {
  const stats = http.get(`${BASE_URL}/stats`).json();
  seatsSoldTwice.add(stats.seats_sold_twice);
  console.log(`claim_mode=${stats.claim_mode}  seats sold=${stats.seats_sold}/${stats.seats}  ` +
              `orders=${stats.orders}  seats sold twice=${stats.seats_sold_twice}`);
}
