const http = require('http');

console.log('🧪 Testing Medicine Availability API...');

// Test 1: Available city
console.log('\n📝 Test 1: Available City (Mumbai)');
testAvailability('Paracetamol', 'Mumbai');

// Test 2: Not available city
setTimeout(() => {
    console.log('\n📝 Test 2: Not Available City (Meerut)');
    testAvailability('Paracetamol', 'Meerut');
}, 2000);

// Test 3: Partial match
setTimeout(() => {
    console.log('\n📝 Test 3: Partial Match (Del)');
    testAvailability('Aspirin', 'Del');
}, 4000);

function testAvailability(medicine, location) {
    const postData = JSON.stringify({ medicine, location });

    const options = {
        hostname: 'localhost',
        port: 8000,
        path: '/api/check-availability',
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Content-Length': Buffer.byteLength(postData)
        }
    };

    const req = http.request(options, (res) => {
        console.log(`📊 Status Code: ${res.statusCode}`);
        
        let data = '';
        res.on('data', (chunk) => {
            data += chunk;
        });
        
        res.on('end', () => {
            try {
                const response = JSON.parse(data);
                console.log(`✅ Medicine: ${response.medicine}`);
                console.log(`📍 Location: ${response.city ? response.city.name + ', ' + response.city.state : 'Not found'}`);
                console.log(`📦 Available: ${response.available ? 'YES' : 'NO'}`);
                console.log(`⏰ Delivery: ${response.delivery_time}`);
                console.log(`🏥 Pharmacies: ${response.pharmacy_count}`);
                if (response.reason) {
                    console.log(`📝 Reason: ${response.reason}`);
                }
                console.log(`💬 Message: ${response.message}`);
            } catch (error) {
                console.log('❌ Error parsing response:', error.message);
                console.log('Raw response:', data);
            }
        });
    });

    req.on('error', (error) => {
        console.error('❌ Request Error:', error.message);
    });

    req.write(postData);
    req.end();
}
