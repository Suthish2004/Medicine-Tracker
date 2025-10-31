const http = require('http');

console.log('🧪 Testing User Profile API...');

// Test 1: Get profile for user 1
console.log('\n📝 Test 1: Get Profile for User 1');
testGetProfile(1);

// Test 2: Save profile for user 1
setTimeout(() => {
    console.log('\n📝 Test 2: Save Profile for User 1');
    testSaveProfile(1, {
        name: "John Doe",
        disease: "Diabetes",
        allergy: "Peanuts",
        blood_group: "O+"
    });
}, 2000);

// Test 3: Get profile for user 2
setTimeout(() => {
    console.log('\n📝 Test 3: Get Profile for User 2');
    testGetProfile(2);
}, 4000);

// Test 4: Save profile for user 2
setTimeout(() => {
    console.log('\n📝 Test 4: Save Profile for User 2');
    testSaveProfile(2, {
        name: "Jane Smith",
        disease: "Hypertension",
        allergy: "Shellfish",
        blood_group: "A+"
    });
}, 6000);

function testGetProfile(userId) {
    const options = {
        hostname: 'localhost',
        port: 8000,
        path: `/api/user-profile/${userId}`,
        method: 'GET'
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
                console.log(`✅ Profile for User ${userId}:`);
                console.log(`👤 Name: ${response.name || 'Not set'}`);
                console.log(`🏥 Disease: ${response.disease || 'Not set'}`);
                console.log(`⚠️ Allergy: ${response.allergy || 'Not set'}`);
                console.log(`🩸 Blood Group: ${response.blood_group || 'Not set'}`);
                console.log(`📅 Updated: ${response.updated_at ? new Date(response.updated_at).toLocaleString() : 'Never'}`);
            } catch (error) {
                console.log('❌ Error parsing response:', error.message);
                console.log('Raw response:', data);
            }
        });
    });

    req.on('error', (error) => {
        console.error('❌ Request Error:', error.message);
    });

    req.end();
}

function testSaveProfile(userId, profileData) {
    const postData = JSON.stringify(profileData);

    const options = {
        hostname: 'localhost',
        port: 8000,
        path: `/api/user-profile/${userId}`,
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
                    console.log(`✅ Profile saved for User ${userId}:`);
                    console.log(`👤 Name: ${response.profile.name}`);
                    console.log(`🏥 Disease: ${response.profile.disease}`);
                    console.log(`⚠️ Allergy: ${response.profile.allergy}`);
                    console.log(`🩸 Blood Group: ${response.profile.blood_group}`);
                    console.log(`📅 Updated: ${new Date(response.profile.updated_at).toLocaleString()}`);
                } else {
                    console.log(`❌ Error saving profile: ${response.message}`);
                }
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
