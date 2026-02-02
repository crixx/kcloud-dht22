const express = require('express');
const app = express();
const PORT = 8005;

app.use(express.json());

app.post('/api/v1/readings', (req, res) => {
	console.log('Received POST /api/v1/readings');
	console.log('Headers:', req.headers);
	console.log('Body:', req.body);
	res.status(200).json({ status: 'success', message: 'Reading received' });
});

app.get('/api/v1/readings', (req, res) => {
	console.log('Received GET /api/v1/readings');
	console.log('Query:', req.query);
	res.status(200).json({ status: 'success', message: 'Endpoint alive' });
});

app.listen(PORT, () => {
	console.log(`Test server listening on http://localhost:${PORT}`);
});

module.exports = app;
