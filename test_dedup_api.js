const http = require('http');

console.log('🧪 Testing User Deduplication API...');

// Test 1: New user
console.log('\n📝 Test 1: New User');
testLogin({
    username: "NewUser",
    email: "newuser@example.com", 
    phone: "1111111111",
    age: 25
});

// Wait a bit, then test same user
setTimeout(() => {
    console.log('\n📝 Test 2: Same User (Same Email)');
    testLogin({
        username: "NewUserUpdated",
        email: "newuser@example.com", 
        phone: "2222222222",
        age: 26
    });
}, 2000);

// Wait a bit, then test same user again
setTimeout(() => {
    console.log('\n📝 Test 3: Same User (Same Username)');
    testLogin({
        username: "NewUser",
        email: "different@example.com", 
        phone: "3333333333",
        age: 27
    });
}, 4000);

function testLogin(userData) {
    const postData = JSON.stringify(userData);

    const options = {
        hostname: 'localhost',
        port: 8000,
        path: '/api/login',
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
                if (response.success) {
                    console.log(`✅ ${response.isNewUser ? 'NEW USER' : 'EXISTING USER'}: ID ${response.userId}`);
                    console.log(`👤 Username: ${response.user.username}`);
                    console.log(`📧 Email: ${response.user.email}`);
                    console.log(`💬 Message: ${response.message}`);
                } else {
                    console.log(`❌ Error: ${response.message}`);
                }
            } catch (error) {
                console.log('❌ Error parsing response:', error.message);
            }
        });
    });

    req.on('error', (error) => {
        console.error('❌ Request Error:', error.message);
    });

    req.write(postData);
    req.end();
}
