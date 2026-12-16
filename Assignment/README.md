# CRM Lead Management REST API

A Node.js, Express and MongoDB REST API for employee authentication and CRM enquiry claiming.

## Requirements

- Node.js 18+
- MongoDB local instance or MongoDB Atlas database
- Postman (recommended for testing)

## Setup

1. Extract the project and open this folder in VS Code.
2. Install dependencies:

   ```bash
   npm install
   ```

3. Copy `.env.example` to `.env`.
4. Update `MONGODB_URI` and set a long, random `JWT_SECRET`.
5. Start MongoDB if you are using a local database.
6. Start the API:

   ```bash
   npm run dev
   ```

The server runs at `http://localhost:5000`.

## API endpoints

| Method | URL | Auth | Purpose |
|---|---|---:|---|
| GET | `/api/health` | No | Health check |
| POST | `/api/auth/register` | No | Register counselor |
| POST | `/api/auth/login` | No | Login counselor |
| POST | `/api/leads` | No | Submit public enquiry |
| GET | `/api/leads/public` | Yes | List unclaimed enquiries |
| GET | `/api/leads/my-leads` | Yes | List enquiries claimed by current counselor |
| PATCH | `/api/leads/:id/claim` | Yes | Claim one enquiry |

For protected routes, send this HTTP header:

```text
Authorization: Bearer YOUR_JWT_TOKEN
```

List endpoints support `?page=1&limit=20` (maximum limit: 100).

## Example requests

### 1. Register an employee

`POST http://localhost:5000/api/auth/register`

```json
{
  "name": "Aarti Sharma",
  "email": "aarti@example.com",
  "password": "StrongPass123"
}
```

Save the returned token.

### 2. Login

`POST http://localhost:5000/api/auth/login`

```json
{
  "email": "aarti@example.com",
  "password": "StrongPass123"
}
```

### 3. Submit a public enquiry (no token)

`POST http://localhost:5000/api/leads`

```json
{
  "name": "Rahul Verma",
  "email": "rahul@example.com",
  "phone": "9876543210",
  "courseInterest": "Full Stack Development",
  "message": "Please share course details."
}
```

### 4. Get all unclaimed enquiries

`GET http://localhost:5000/api/leads/public`

Add the Bearer token.

### 5. Claim an enquiry

`PATCH http://localhost:5000/api/leads/LEAD_ID/claim`

Add the Bearer token. The API uses one conditional MongoDB update (`findOneAndUpdate`) so only one counselor can successfully claim a lead.

### 6. Get enquiries claimed by the logged-in employee

`GET http://localhost:5000/api/leads/my-leads`

Add the Bearer token.

## Business rules implemented

- Public enquiry submission is unauthenticated.
- Only authenticated employees can view public leads or claim leads.
- Public leads are those with `claimedBy: null`.
- Claiming sets `claimedBy` and `claimedAt`.
- A claimed lead is excluded from the public list.
- A counselor's private list filters by the authenticated employee ID; clients cannot supply another employee ID.
- A lead can be claimed only once. A second claim attempt receives HTTP `409 Conflict`.
- Passwords are hashed with bcrypt.
- JWTs are verified by authentication middleware.
- Input validation, basic rate limiting, Helmet headers, pagination and centralized error handling are included.

## Suggested Postman test sequence

1. Register counselor A and save token A.
2. Register counselor B and save token B.
3. Submit a lead without a token.
4. With token A, fetch `/api/leads/public` and copy a lead ID.
5. With token A, claim that lead.
6. With token A, fetch `/api/leads/my-leads`; the lead should appear.
7. With token B, fetch `/api/leads/public`; the claimed lead should no longer appear.
8. With token B, try claiming the same lead; expect `409 Conflict`.
9. With token B, fetch `/api/leads/my-leads`; counselor A's lead should not appear.

## Notes before production

For a production deployment, consider restricting public registration to approved company employees, adding email verification and password reset, and introducing audit logs and automated tests. Public registration is open here to satisfy the assignment's register API requirement.
