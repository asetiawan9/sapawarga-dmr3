# Auth-Gated Testing Playbook (Emergent Google Auth)

## Create Test Session
```bash
mongosh --eval "
use('test_database');
var userId = 'test-user-' + Date.now();
var sessionToken = 'test_session_' + Date.now();
db.users.insertOne({
  id: userId, user_id: userId,
  email: 'test.user.' + Date.now() + '@example.com',
  name: 'Test User', role: 'warga', status: 'active',
  created_at: new Date()
});
db.user_sessions.insertOne({
  user_id: userId, session_token: sessionToken,
  expires_at: new Date(Date.now() + 7*24*60*60*1000),
  created_at: new Date()
});
print('Session token: ' + sessionToken);
print('User ID: ' + userId);
"
```

## Test Endpoints
```bash
curl -X GET "$API/api/auth/me" -H "Authorization: Bearer <session_token>"
curl -X GET "$API/api/auth/me" --cookie "session_token=<token>"
```

## Cleanup
```bash
mongosh --eval "
use('test_database');
db.users.deleteMany({email: /test\.user\./});
db.user_sessions.deleteMany({session_token: /test_session/});
"
```
