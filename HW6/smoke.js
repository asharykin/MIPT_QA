import http from 'k6/http';
import { check, sleep } from 'k6';

export default function () {
  const res = http.get('http://localhost:3333/api/quotes');

  check(res, {
    'status 200': (r) => r.status === 200,
    'array is not empty': (r) => r.json('quotes').length > 0,
    'fast response': (r) => r.timings.duration < 1000,
  });

  sleep(1);
}