// whatsapp_send.js
const twilio = require('twilio');

// 🔹 Replace with your Twilio credentials
const accountSid = 'YOUR_ACCOUNT_SID';
const authToken = 'YOUR_AUTH_TOKEN';
const client = twilio(accountSid, authToken);

client.messages
  .create({
     from: 'whatsapp:+14155238886',  // Twilio sandbox number
     to: 'whatsapp:+91XXXXXXXXXX',   // YOUR WhatsApp number
     body: 'Hello Vidya! 💚 Your medicine order has been placed successfully. Thank you for using our service!'
   })
  .then(message => console.log('✅ Message sent successfully! SID:', message.sid))
  .catch(err => console.error('❌ Error:', err));
