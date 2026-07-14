# How to Run the Waste Operations Platform

## 🚀 Quick Start Guide

### Step 1: Install Dependencies

Make sure you have Python 3.8+ installed, then install required packages:

```bash
pip install -r requirements.txt
```

**Required packages:**
- Flask
- Flask-CORS
- TensorFlow
- OpenCV
- NumPy
- Pillow
- Requests

### Step 2: Initialize Database & Seed Sample Data

The database will be created automatically on first run, but you need to seed sample data for analytics:

```bash
python seed_data.py
```

This creates:
- 1 sample sector (SECTOR_001)
- 3 sample drivers (driver001, driver002, driver003)
- 5 sample users (user001-user005)
- ~50-100 sample collections (last 7 days)
- 10 pending collections

**Expected output:**
```
============================================================
Seeding Sample Data for Analytics
============================================================
✓ Created sector: SECTOR_001
✓ Created driver: driver001
✓ Created driver: driver002
✓ Created driver: driver003
✓ Created user: user001
...
✓ Created 85 sample collections
============================================================
✓ Data seeding complete!
============================================================
```

### Step 3: Start Flask Server

```bash
python app.py
```

**Expected output:**
```
============================================================
Waste Segregation System - Flask Backend
============================================================
Database: waste_system.db
Model path: models/waste_classifier.keras
Model exists: False
NOTE: Using untrained model (fallback). Train with train.py for better accuracy.
============================================================
Starting Flask server on http://localhost:5000
============================================================
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

### Step 4: Access the Application

Open your web browser and navigate to:

```
http://localhost:5000/home
```

## 🎯 Testing Different Roles

### Option 1: Household User

1. Click **"Household User"** card on homepage
2. Login with:
   - User ID: `user001` (or any user from seed data)
   - Password: `password` (or any password - auto-creates account)
3. You'll be redirected to **User Dashboard**
4. Features:
   - Submit waste (webcam or upload)
   - View submission history
   - Track earnings

### Option 2: Driver

1. Click **"Operations Center"** card
2. Login with:
   - User ID: `driver001` (or driver002, driver003)
   - Password: `password`
3. You'll be redirected to **Driver Dashboard**
4. Features:
   - View sector map with household markers
   - Click markers to collect waste
   - Enter waste type and weight
   - Track completion percentage

### Option 3: Operations/Admin/CEO

1. Click **"Operations Center"** card
2. Login with:
   - User ID: `admin001` (or any - will auto-create as EMPLOYEE)
   - Password: `password`
3. You'll be redirected to **Operations Dashboard**
4. Features:
   - View real-time KPIs
   - See waste distribution charts
   - Daily collection trends
   - Sector performance
   - Driver performance metrics
   - Revenue breakdown (ADMIN/CEO only)

**To create ADMIN/CEO account:**
- First login creates as EMPLOYEE
- You can manually update role in database or create via script

### Option 4: Industry Partner

1. Click **"Industry Partner"** card
2. Login with:
   - User ID: `industry001`
   - Password: `password`
3. You'll be redirected to **Industry Dashboard**
4. Features:
   - View available waste
   - Submit waste requests
   - Track allocations

## 📊 Viewing Analytics

### Access Analytics Dashboard

1. Login as ADMIN or CEO role
2. Navigate to Operations Center (`/central_dashboard`)
3. You'll see:
   - **KPI Cards**: Today's waste, incentives, revenue, drivers, pending
   - **Waste Distribution**: Doughnut chart showing waste types
   - **Daily Trend**: Bar chart of last 7 days
   - **Sector Performance**: Progress bars for each sector
   - **Driver Performance**: Table with completion scores
   - **Revenue Breakdown**: Bar and pie charts (ADMIN/CEO only)

### Charts Auto-Update

- Charts load on page open
- Auto-refresh every 30 seconds
- Manual refresh available

## 🗺️ Testing Driver Map

1. Login as `driver001`
2. Go to Driver Dashboard
3. You'll see:
   - Full-screen map with sector boundary
   - Household markers (Red = Pending, Green = Collected)
   - Floating panel with completion stats
4. Click a marker → Collection modal opens
5. Enter:
   - Waste Type (Organic, Plastic, Metal, etc.)
   - Weight (kg)
   - AI Validation (OK/Flag)
6. Click "Mark Collected"
7. Map updates in real-time

## 🔧 Troubleshooting

### Database Issues

If you get database errors:
```bash
# Delete existing database and recreate
rm waste_system.db
python seed_data.py
```

### Port Already in Use

If port 5000 is busy:
```python
# Edit app.py, change port:
app.run(debug=True, host='0.0.0.0', port=5001)
```

### No Data in Analytics

Make sure you ran `seed_data.py`:
```bash
python seed_data.py
```

### Charts Not Loading

1. Check browser console for errors (F12)
2. Verify Chart.js CDN is accessible
3. Check network tab for API errors
4. Ensure you're logged in with proper role

### Webcam Not Working

1. Grant browser camera permissions
2. Use HTTPS or localhost (required for getUserMedia)
3. Check browser console for errors

## 📝 Sample Login Credentials

After running `seed_data.py`, you can use:

| Role | User ID | Password | Access |
|------|---------|----------|--------|
| User | user001 | any | User Dashboard |
| Driver | driver001 | any | Driver Dashboard (Map) |
| Driver | driver002 | any | Driver Dashboard (Map) |
| Driver | driver003 | any | Driver Dashboard (Map) |
| Admin | admin001 | any | Operations Dashboard |
| CEO | ceo001 | any | Full Analytics + Revenue |

**Note:** Password can be anything - system auto-creates accounts on first login.

## 🎨 Features to Test

### 1. User Module
- ✅ Webcam capture
- ✅ Image upload
- ✅ Waste classification
- ✅ Incentive calculation
- ✅ History tracking

### 2. Driver Module
- ✅ Sector map view
- ✅ Household markers
- ✅ Collection workflow
- ✅ Real-time updates

### 3. Analytics Dashboard
- ✅ Real-time KPIs
- ✅ Waste distribution charts
- ✅ Daily trends
- ✅ Sector performance
- ✅ Driver metrics
- ✅ Revenue breakdown

### 4. Industry Module
- ✅ Available waste view
- ✅ Request submission
- ✅ Allocation tracking

## 🚀 Production Notes

For production deployment:
1. Set `debug=False` in `app.py`
2. Use proper secret key (not `os.urandom(24)`)
3. Use production database (PostgreSQL/MySQL)
4. Add proper authentication (JWT tokens)
5. Enable HTTPS
6. Add rate limiting
7. Set up proper logging

---

**Ready to run!** Start with `python app.py` and visit `http://localhost:5000/home`
