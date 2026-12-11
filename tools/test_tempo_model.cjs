'use strict';
const assert=require('node:assert/strict');
const {condition,forecastRows,daily}=require('../tempo.js');
const cases=[['clearsky_day',2,'sun'],['partlycloudy_day',2,'partly'],['clearsky_night',2,'night'],['cloudy',2,'cloud'],['lightrain',2,'drizzle'],['rain',2,'rain'],['rainandthunder',2,'storm'],['fog',2,'fog'],['cloudy',14,'wind'],['snow',2,'snow'],['partlycloudy_night',2,'partly-night'],['sleet',2,'sleet'],[null,2,'unknown']];
for(const [code,wind,want] of cases)assert.equal(condition(code,wind),want);
const row=(time,one,six)=>({time,data:{instant:{details:{air_temperature:20,wind_speed:2}},...(one===null?{}:{next_1_hours:{summary:{symbol_code:'rain'},details:{precipitation_amount:one}}}),...(six===null?{}:{next_6_hours:{summary:{symbol_code:'rain'},details:{precipitation_amount:six}}})}});
// 02 UTC is 23h local, 03 UTC midnight. One-hour period and six-hour period overlap intentionally.
const rows=[row('2026-12-11T02:00:00Z',2,99),row('2026-12-11T03:00:00Z',null,6),row('2026-12-11T09:00:00Z',null,null)];
let d=daily(rows);assert.equal(d.length,2);assert.equal(d[0].rain,2);assert.equal(d[1].rain,6);assert.equal(d[0].covered,1);assert.equal(d[1].covered,6);assert.equal(d[1].estimated,true);
// Six-hour period starting 21h local crosses midnight, allocated proportionally, marked estimated.
d=daily([row('2026-12-11T00:00:00Z',null,12),row('2026-12-11T06:00:00Z',null,null)]);assert.equal(d[0].rain,6);assert.equal(d[1].rain,6);assert.equal(d[0].estimated,true);assert.equal(d[1].covered,3);
d=daily([row('2026-12-11T02:00:00Z',null,9),row('2026-12-11T03:00:00Z',null,null)]);assert.equal(d[0].known,false);
let data={properties:{timeseries:rows}};assert.equal(forecastRows(data,Date.parse('2026-12-11T02:45:00Z')).length,3);
assert.throws(()=>forecastRows(data,Date.parse('2026-12-12T00:00:00Z')));assert.throws(()=>forecastRows({},Date.now()));assert.throws(()=>forecastRows(data,Date.parse('2026-12-10T00:00:00Z')));
console.log('PASS: 13 weather mappings, hourly/6-hour nonoverlap, midnight allocation, missing data, invalid/stale forecasts. Synthetic data only.');
