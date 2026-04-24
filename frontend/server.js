const http = require('http');
const server = http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end('<html><body dir="rtl"><h1>SmartBasket - בקרוב</h1></body></html>');
});
server.listen(3000, () => console.log('Frontend stub running on port 3000'));
