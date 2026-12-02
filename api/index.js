const { server } = require('../preview/server');
const app = server();
module.exports = (req, res) => app.emit('request', req, res);
