const express = require('express');
const bodyParser = require('body-parser');
const app = express();
const port = 8000;  // same as your existing localhost port

// Twilio setup - using environment variables for security
require('dotenv').config();
const accountSid = process.env.TWILIO_ACCOUNT_SID;
const authToken = process.env.TWILIO_AUTH_TOKEN;
const client = require('twilio')(accountSid, authToken);

app.use(bodyParser.urlencoded({ extended: false }));

// ✅ When someone sends a WhatsApp message, this route handles it
app.post('/whatsapp', (req, res) => {
  const fromNumber = req.body.From;
  const message = req.body.Body.trim().toLowerCase();

  console.log('Received message:', message);

  if (message.includes('order')) {
    client.messages
      .create({
        from: 'whatsapp:+14155238886', // Twilio sandbox number
        to: fromNumber,
        body: '💊 Your order placed successfully! Thank you for using Medicine Tracker.',
      })
      .then(() => console.log('✅ Reply sent successfully'))
      .catch(err => console.error('Error sending message:', err));
  }

  res.send('<Response></Response>');
});

app.listen(port, () => {
  console.log(`🚀 Server running on http://localhost:${port}`);
});
