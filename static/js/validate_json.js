const fs = require('fs');
const path = require('path');

console.log('🔍 JSON File Validation Tool');
console.log('============================\n');

// Files to validate
const filesToValidate = [
    {
        name: 'login_data.json',
        path: path.join(__dirname, 'login_data.json'),
        requiredFields: ['users', 'nextId'],
        defaultStructure: { users: [], nextId: 1 }
    },
    {
        name: 'medicine_availability.json',
        path: path.join(__dirname, 'medicine_availability.json'),
        requiredFields: ['cities', 'medicines'],
        defaultStructure: { cities: [], medicines: [] }
    }
];

// User profiles directory
const userProfilesDir = path.join(__dirname, 'user_profiles');

function validateJSONFile(fileInfo) {
    console.log(`📄 Validating ${fileInfo.name}...`);
    
    try {
        if (!fs.existsSync(fileInfo.path)) {
            console.log(`   ❌ File does not exist`);
            return false;
        }
        
        const content = fs.readFileSync(fileInfo.path, 'utf8');
        
        if (!content.trim()) {
            console.log(`   ❌ File is empty`);
            return false;
        }
        
        const data = JSON.parse(content);
        console.log(`   ✅ File is valid JSON`);
        
        // Check required fields
        let hasAllFields = true;
        for (const field of fileInfo.requiredFields) {
            if (!(field in data)) {
                console.log(`   ❌ Missing required field: ${field}`);
                hasAllFields = false;
            } else {
                console.log(`   ✅ Field '${field}' exists`);
            }
        }
        
        // Show data counts
        if (data.users) console.log(`   📊 Users: ${data.users.length}`);
        if (data.cities) console.log(`   📊 Cities: ${data.cities.length}`);
        if (data.medicines) console.log(`   📊 Medicines: ${data.medicines.length}`);
        if (data.nextId) console.log(`   📊 Next ID: ${data.nextId}`);
        
        return hasAllFields;
        
    } catch (error) {
        console.log(`   ❌ JSON Parse Error: ${error.message}`);
        return false;
    }
}

function validateUserProfiles() {
    console.log(`📁 Validating user profiles directory...`);
    
    try {
        if (!fs.existsSync(userProfilesDir)) {
            console.log(`   ⚠️ User profiles directory does not exist`);
            return true; // This is okay, directory will be created when needed
        }
        
        const files = fs.readdirSync(userProfilesDir);
        const jsonFiles = files.filter(file => file.endsWith('.json'));
        
        console.log(`   📊 Found ${jsonFiles.length} profile files`);
        
        let validProfiles = 0;
        let invalidProfiles = 0;
        
        for (const file of jsonFiles) {
            const filePath = path.join(userProfilesDir, file);
            try {
                const content = fs.readFileSync(filePath, 'utf8');
                const data = JSON.parse(content);
                
                // Check required profile fields
                const requiredFields = ['name', 'disease', 'allergy', 'blood_group', 'userId'];
                const hasRequiredFields = requiredFields.every(field => field in data);
                
                if (hasRequiredFields) {
                    validProfiles++;
                } else {
                    console.log(`   ❌ Invalid profile structure: ${file}`);
                    invalidProfiles++;
                }
                
            } catch (error) {
                console.log(`   ❌ Corrupted profile file: ${file} - ${error.message}`);
                invalidProfiles++;
            }
        }
        
        console.log(`   ✅ Valid profiles: ${validProfiles}`);
        if (invalidProfiles > 0) {
            console.log(`   ❌ Invalid profiles: ${invalidProfiles}`);
        }
        
        return invalidProfiles === 0;
        
    } catch (error) {
        console.log(`   ❌ Error reading user profiles directory: ${error.message}`);
        return false;
    }
}

function createBackup(filePath) {
    try {
        const backupDir = path.join(__dirname, 'backups');
        if (!fs.existsSync(backupDir)) {
            fs.mkdirSync(backupDir, { recursive: true });
        }
        
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
        const fileName = path.basename(filePath);
        const backupPath = path.join(backupDir, `${fileName}_backup_${timestamp}`);
        
        fs.copyFileSync(filePath, backupPath);
        console.log(`   💾 Backup created: ${backupPath}`);
        return true;
    } catch (error) {
        console.log(`   ❌ Failed to create backup: ${error.message}`);
        return false;
    }
}

function fixJSONFile(fileInfo) {
    console.log(`🛠️ Attempting to fix ${fileInfo.name}...`);
    
    try {
        // Create backup first
        if (fs.existsSync(fileInfo.path)) {
            createBackup(fileInfo.path);
        }
        
        // Write default structure
        fs.writeFileSync(fileInfo.path, JSON.stringify(fileInfo.defaultStructure, null, 2));
        console.log(`   ✅ File fixed with default structure`);
        return true;
        
    } catch (error) {
        console.log(`   ❌ Failed to fix file: ${error.message}`);
        return false;
    }
}

// Main validation process
async function main() {
    let allValid = true;
    
    // Validate main JSON files
    for (const fileInfo of filesToValidate) {
        const isValid = validateJSONFile(fileInfo);
        if (!isValid) {
            allValid = false;
            console.log(`\n🛠️ Would you like to fix ${fileInfo.name}? (This will create a backup and restore default structure)`);
            // In a real scenario, you might want to ask for user input
            // For now, we'll just show what would happen
            console.log(`   To fix: fs.writeFileSync('${fileInfo.path}', JSON.stringify(${JSON.stringify(fileInfo.defaultStructure, null, 2)}, null, 2));`);
        }
        console.log(''); // Empty line for readability
    }
    
    // Validate user profiles
    const profilesValid = validateUserProfiles();
    if (!profilesValid) {
        allValid = false;
    }
    
    console.log('\n📊 Validation Summary');
    console.log('====================');
    console.log(`Overall Status: ${allValid ? '✅ All files are valid' : '❌ Some files have issues'}`);
    
    if (!allValid) {
        console.log('\n💡 Recommendations:');
        console.log('1. Use the JSON Health Monitor at: http://localhost:8000/json_health_monitor.html');
        console.log('2. Check server logs for detailed error messages');
        console.log('3. Consider running the recovery endpoints manually');
        console.log('4. Ensure the server is running before accessing the health monitor');
    }
    
    console.log('\n✅ Validation complete!');
}

// Run validation
main().catch(console.error);
