import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = 'http://localhost:3333';

const RPS_STEPS = [25, 50, 75, 100, 125];
const STEP_SECONDS = 30;

const SHARE_QUOTES = 0.45;
const SHARE_RATINGS = 0.25;
const SHARE_ORDER = 0.15;

function makeStages(share) {
  const stages = [];
  for (let i = 0; i < RPS_STEPS.length; i++) {
    const rate = Math.round(RPS_STEPS[i] * share);
    stages.push({ duration: '3s', target: rate });
    stages.push({ duration: '27s', target: rate });
  }
  return stages;
}

function makeScenario(funcName, share) {
  return {
    executor: 'ramping-arrival-rate',
    exec: funcName,
    startRate: 1,
    timeUnit: '1s',
    preAllocatedVUs: 40,
    maxVUs: 300,
    stages: makeStages(share),
  };
}

const thresholds = {
  http_req_duration: ['p(95)<150', 'p(99)<300'],
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.99'],
};

const ENDPOINTS = ['get_quotes', 'get_ratings', 'post_pizza', 'post_ratings'];
for (let i = 1; i <= RPS_STEPS.length; i++) {
  thresholds['http_reqs{step:' + i + '}'] = ['count>=0'];
  thresholds['http_req_failed{step:' + i + '}'] = ['rate>=0'];
  thresholds['http_req_duration{step:' + i + '}'] = ['p(95)>=0'];
  for (let j = 0; j < ENDPOINTS.length; j++) {
    thresholds['http_req_duration{ep:' + ENDPOINTS[j] + ',step:' + i + '}'] = ['p(95)>=0'];
  }
}

export const options = {
  scenarios: {
    quotes: makeScenario('readQuotes', SHARE_QUOTES),
    ratings: makeScenario('readRatings', SHARE_RATINGS),
    order: makeScenario('orderPizza', SHARE_ORDER),
  },
  thresholds: thresholds,
  summaryTrendStats: ['avg', 'med', 'p(95)', 'p(99)', 'max'],
};

export function setup() {
  const stamp = Date.now();
  const creds = JSON.stringify({
    username: 'user_' + stamp,
    password: 'pass_' + stamp,
  });
  const params = { headers: { 'Content-Type': 'application/json' } };

  const reg = http.post(BASE_URL + '/api/users', creds, params);
  check(reg, { 'registration 201': (r) => r.status === 201 });

  const login = http.post(BASE_URL + '/api/users/token/login', creds, params);
  check(login, {
    'login 200': (r) => r.status === 200,
    'token received': (r) => r.status === 200 && r.json('token') !== '',
  });

  console.log('Ladder starts at ' + new Date().toTimeString().slice(0, 8));

  return { token: login.json('token'), start: Date.now() };
}

function getStep(data) {
  const passed = (Date.now() - data.start) / 1000;
  let step = Math.floor(passed / STEP_SECONDS) + 1;
  if (step > RPS_STEPS.length) {
    step = RPS_STEPS.length;
  }
  return String(step);
}

function authHeaders(token) {
  return {
    'Content-Type': 'application/json',
    Authorization: 'Token ' + token,
  };
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

export function readQuotes(data) {
  const res = http.get(BASE_URL + '/api/quotes', {
    tags: { ep: 'get_quotes', step: getStep(data) },
  });

  check(res, {
    'quotes: status 200': (r) => r.status === 200,
    'quotes: not empty': (r) => r.status === 200 && r.json('quotes').length > 0,
  });
}

export function readRatings(data) {
  const res = http.get(BASE_URL + '/api/ratings', {
    headers: authHeaders(data.token),
    tags: { ep: 'get_ratings', step: getStep(data) },
  });

  check(res, {
    'ratings: status 200': (r) => r.status === 200,
    'ratings: list in body': (r) => r.status === 200 && Array.isArray(r.json('ratings')),
  });
}

export function orderPizza(data) {
  const pizzaBody = JSON.stringify({
    maxCaloriesPerSlice: randomInt(400, 1200),
    mustBeVegetarian: Math.random() < 0.5,
    minNumberOfToppings: 2,
    maxNumberOfToppings: randomInt(2, 6),
  });

  const pizzaRes = http.post(BASE_URL + '/api/pizza', pizzaBody, {
    headers: authHeaders(data.token),
    tags: { ep: 'post_pizza', step: getStep(data) },
  });

  check(pizzaRes, {
    'pizza: status 200': (r) => r.status === 200,
    'pizza: has id': (r) => r.status === 200 && r.json('pizza.id') > 0,
  });

  if (pizzaRes.status !== 200) {
    return;
  }

  const pizzaId = pizzaRes.json('pizza.id');

  sleep(0.3);

  const ratingBody = JSON.stringify({
    pizza_id: pizzaId,
    stars: randomInt(1, 5),
  });

  const ratingRes = http.post(BASE_URL + '/api/ratings', ratingBody, {
    headers: authHeaders(data.token),
    tags: { ep: 'post_ratings', step: getStep(data) },
  });

  check(ratingRes, {
    'rating: status 201': (r) => r.status === 201,
  });
}