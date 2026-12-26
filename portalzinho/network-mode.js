// Passive browser hints; no tracking, extra request or server-side inference.
export function classifyNetwork(connection, {online=true, transfer=null}={}) {
  if(online===false)return 'offline';
  const type=String(connection?.effectiveType||'').toLowerCase();
  const down=Number(connection?.downlink),rtt=Number(connection?.rtt);
  if(type==='slow-2g'||type==='2g'||(down>0&&down<=.8)||(type==='3g'&&rtt>750))return 'slow';
  if(transfer&&transfer.transferSize>0&&transfer.encodedBodySize>=100000){
    const ms=transfer.responseEnd-transfer.responseStart;
    if(ms>=1000&&transfer.encodedBodySize*8/ms/1000<=.65)return 'slow';
    if(ms>0&&transfer.encodedBodySize*8/ms/1000>=2)return 'fast';
  }
  if(type==='4g'&&down>=1.5&&rtt>0&&rtt<=500)return 'fast';
  return 'unknown';
}
