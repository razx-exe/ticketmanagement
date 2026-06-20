"""
Bus Ticket Management System - Admin & Passenger Roles
CBSE Class 12 Computer Science Project
Database: MySQL (FreeSQLDatabase)
"""

from flask import Flask, render_template_string, request, jsonify, redirect, url_for, session
import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'bus_ticket_secret_key_12th_2024'

# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================
DB_CONFIG = {
    'host': 'sql12.freesqldatabase.com',
    'user': 'sql12830941',
    'password': 'dWeYdFy5kw',  # ⚠️ REPLACE WITH YOUR ACTUAL DATABASE PASSWORD
    'database': 'sql12830941',
    'port': 3306
}

ADMIN_PASSWORD = 'admin123'

# ==========================================
# 2. HTML TEMPLATES
# ==========================================
LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta charset="UTF-8">
    <title>Bus Booking System - Login</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; display: flex; align-items: center; justify-content: center; margin: 0; }
        .login-container { background: white; border-radius: 10px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); width: 100%; max-width: 400px; padding: 40px 30px; text-align: center; }
        .role-selector { display: flex; gap: 15px; margin-bottom: 20px; }
        .role-btn { flex: 1; padding: 10px; border: 2px solid #ddd; background: white; border-radius: 5px; cursor: pointer; font-weight: bold;}
        .role-btn.active { border-color: #667eea; background: #f0f4ff; color: #667eea; }
        input { width: 90%; padding: 10px; margin-bottom: 20px; border: 1px solid #ddd; border-radius: 5px; text-align: center;}
        button[type="submit"] { width: 100%; padding: 12px; background: #667eea; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold;}
        .error { color: #e74c3c; margin-bottom: 15px; font-weight: bold; }
    </style>
</head>
<body>
    <div class="login-container">
        <h1>🚌 Intercity Express</h1>
        <p>Bus Ticket Management System</p>
        {% if error %}<div class="error">{{ error }}</div>{% endif %}
        <form method="POST">
            <div class="role-selector">
                <button type="button" class="role-btn active" onclick="selectRole('admin')">Admin</button>
                <button type="button" class="role-btn" onclick="selectRole('passenger')">Passenger</button>
            </div>
            <input type="hidden" id="role" name="role" value="admin">
            <input type="password" id="password" name="password" required placeholder="Enter Admin Password">
            <button type="submit">Login</button>
        </form>
    </div>
    <script>
        function selectRole(role) {
            document.getElementById('role').value = role;
            document.querySelectorAll('.role-btn').forEach(btn => btn.classList.remove('active'));
            event.target.classList.add('active');
            const pwd = document.getElementById('password');
            if (role === 'passenger') { pwd.value = '0'; pwd.style.display = 'none'; } 
            else { pwd.value = ''; pwd.style.display = 'block'; pwd.placeholder = 'Enter Admin Password'; }
        }
    </script>
</body>
</html>
"""

ADMIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin Panel</title>
    <style>
        body { font-family: sans-serif; background: #f5f7fa; margin: 0; }
        .header { background: #667eea; color: white; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; }
        .header a { color: white; text-decoration: none; font-weight: bold; background: rgba(0,0,0,0.1); padding: 8px 15px; border-radius: 4px;}
        .container { max-width: 1200px; margin: 20px auto; padding: 20px; background: white; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
        .tabs { display: flex; gap: 10px; margin-bottom: 20px; border-bottom: 2px solid #eee; padding-bottom: 10px; }
        .tab-btn { padding: 10px 20px; cursor: pointer; border: none; background: none; font-size: 16px; }
        .tab-btn.active { color: #667eea; border-bottom: 3px solid #667eea; font-weight: bold; }
        .tab-content { display: none; }
        .tab-content.active { display: block; }
        input, select { padding: 8px; margin: 5px 10px 15px 0; width: 180px; border: 1px solid #ccc; border-radius: 4px; background: white; }
        button { padding: 9px 18px; background: #667eea; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold;}
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f8f9fa; }
        .step-badge { background: #333; color: white; padding: 3px 8px; border-radius: 12px; font-size: 12px; margin-right: 10px; }
    </style>
</head>
<body>
    <div class="header">
        <h2>🛠️ Admin Control Panel</h2>
        <a href="/logout">Logout</a>
    </div>
    <div class="container">
        <div class="tabs">
            <button class="tab-btn active" onclick="showTab('buses')"><span class="step-badge">Step 1</span> Manage Fleet</button>
            <button class="tab-btn" onclick="showTab('routes')"><span class="step-badge">Step 2</span> Manage Destinations</button>
            <button class="tab-btn" onclick="showTab('schedules')"><span class="step-badge">Step 3</span> Deploy Schedules</button>
        </div>

        <div id="buses" class="tab-content active">
            <h3>Add New Bus Fleet</h3>
            <p style="color:#666; font-size:14px;">First, register physical buses into your database system.</p>
            <form onsubmit="addBus(event)">
                <input type="text" id="bus_name" placeholder="Fleet Name (e.g., Orange Travels)" required>
                <input type="text" id="bus_number" placeholder="Vehicle Number (TS 09 XX 1234)" required>
                <select id="bus_type" required>
                    <option value="AC Sleeper">AC Sleeper</option>
                    <option value="AC Semi-Sleeper">AC Semi-Sleeper</option>
                    <option value="Non-AC Seater">Non-AC Seater</option>
                </select>
                <input type="number" id="total_seats" placeholder="Total Seats" value="40" required>
                <button type="submit">Register Bus</button>
            </form>
            <div id="bus-list"></div>
        </div>

        <div id="routes" class="tab-content">
            <h3>Create Destinations & Routes</h3>
            <p style="color:#666; font-size:14px;">Second, define the origin and destination cities available for passengers.</p>
            <form onsubmit="addRoute(event)">
                <input type="text" id="route_name" placeholder="Route Identifer Name" required>
                <input type="text" id="source" placeholder="Origin City" required>
                <input type="text" id="dest" placeholder="Destination City" required>
                <input type="number" id="dist" placeholder="Distance (km)" required>
                <input type="number" id="fare" placeholder="Base Fare (₹)" required>
                <button type="submit">Save Destination</button>
            </form>
            <div id="route-list"></div>
        </div>

        <div id="schedules" class="tab-content">
            <h3>Deploy Active Schedule</h3>
            <p style="color:#666; font-size:14px;">Finally, assign a Bus to a Destination Route on a specific date. Passengers will only see deployed schedules.</p>
            <form onsubmit="addSchedule(event)">
                <select id="sch_bus" required></select>
                <select id="sch_route" required></select>
                <input type="date" id="sch_date" required>
                <button type="submit">Publish Schedule</button>
            </form>
            <div id="schedule-list"></div>
        </div>
    </div>

    <script>
        function showTab(id) {
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            document.getElementById(id).classList.add('active');
            event.target.classList.add('active');
        }

        function loadData() {
            fetch('/api/buses').then(r=>r.json()).then(d => {
                let html = '<table><tr><th>Fleet Partner</th><th>Vehicle Registration</th><th>Class</th><th>Capacity</th></tr>';
                let opts = '';
                d.forEach(b => {
                    html += `<tr><td><b>${b.bus_name}</b></td><td>${b.bus_number}</td><td>${b.bus_type}</td><td>${b.total_seats} Seats</td></tr>`;
                    opts += `<option value="${b.bus_id}">${b.bus_name} (${b.bus_type})</option>`;
                });
                document.getElementById('bus-list').innerHTML = html + '</table>';
                document.getElementById('sch_bus').innerHTML = opts;
            });

            fetch('/api/routes').then(r=>r.json()).then(d => {
                let html = '<table><tr><th>Route Tag</th><th>Origin</th><th>Destination</th><th>Distance Baseline</th><th>Standard Ticket Fare</th></tr>';
                let opts = '';
                d.forEach(rt => {
                    html += `<tr><td>${rt.route_name}</td><td><b>${rt.source_city}</b></td><td><b>${rt.destination_city}</b></td><td>${rt.distance_km} km</td><td>₹${rt.base_fare}</td></tr>`;
                    opts += `<option value="${rt.route_id}">${rt.source_city} ➔ ${rt.destination_city}</option>`;
                });
                document.getElementById('route-list').innerHTML = html + '</table>';
                document.getElementById('sch_route').innerHTML = opts;
            });

            fetch('/api/schedules').then(r=>r.json()).then(d => {
                let html = '<table><tr><th>Operator & Class</th><th>Line Segment</th><th>Travel Date</th><th>Inventory Remaining</th></tr>';
                d.forEach(s => html += `<tr><td><b>${s.bus_name}</b> (${s.bus_type})</td><td>${s.route_name}</td><td>${s.travel_date}</td><td><b>${s.available_seats}</b></td></tr>`);
                document.getElementById('schedule-list').innerHTML = html + '</table>';
            });
        }

        function addBus(e) {
            e.preventDefault();
            fetch('/api/buses', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    bus_name: document.getElementById('bus_name').value,
                    bus_number: document.getElementById('bus_number').value,
                    bus_type: document.getElementById('bus_type').value,
                    total_seats: document.getElementById('total_seats').value
                })
            }).then(() => { e.target.reset(); loadData(); });
        }

        function addRoute(e) {
            e.preventDefault();
            fetch('/api/routes', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    route_name: document.getElementById('route_name').value,
                    source_city: document.getElementById('source').value,
                    destination_city: document.getElementById('dest').value,
                    distance_km: document.getElementById('dist').value,
                    base_fare: document.getElementById('fare').value
                })
            }).then(() => { e.target.reset(); loadData(); });
        }

        function addSchedule(e) {
            e.preventDefault();
            fetch('/api/schedules', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    bus_id: document.getElementById('sch_bus').value,
                    route_id: document.getElementById('sch_route').value,
                    travel_date: document.getElementById('sch_date').value
                })
            }).then(() => { e.target.reset(); loadData(); });
        }

        window.onload = loadData;
    </script>
</body>
</html>
"""

PASSENGER_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Book Passenger Tickets</title>
    <style>
        body { font-family: sans-serif; background: #f5f7fa; margin: 0; }
        .header { background: #764ba2; color: white; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; }
        .header a { color: white; text-decoration: none; font-weight: bold; background: rgba(0,0,0,0.1); padding: 8px 15px; border-radius: 4px;}
        .container { max-width: 850px; margin: 20px auto; padding: 20px; background: white; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
        
        .search-box { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
        input, select { padding: 12px; width: 180px; border: 1px solid #ccc; border-radius: 4px; font-size: 14px; background: white; cursor: pointer; }
        input[type="date"] { cursor: text; }
        input:focus, select:focus { outline: 2px solid #764ba2; }
        
        button { padding: 12px 24px; background: #764ba2; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; font-size: 14px;}
        button:hover { background: #5a397d; }
        
        .bus-card { border: 1px solid #e1e8ed; padding: 20px; margin-top: 15px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; background: #fff; transition: transform 0.2s; }
        .bus-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
        .bus-info h4 { margin: 0 0 5px 0; color: #333; font-size: 18px; }
        .bus-info p { margin: 4px 0; color: #666; font-size: 14px; }
        .seats-tag { font-weight: bold; color: #2ecc71; }
        .seats-low { font-weight: bold; color: #e74c3c; }

        /* --- VISUAL SEAT SELECTION MODAL CSS (FIXED SCROLLING & OVERFLOW) --- */
        .modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.6); backdrop-filter: blur(4px); }
        .modal-content { 
            background-color: #fff; 
            margin: 2% auto; 
            padding: 25px; 
            border-radius: 12px; 
            width: 90%; 
            max-width: 600px; 
            box-shadow: 0 10px 30px rgba(0,0,0,0.3); 
            animation: slideIn 0.3s; 
            /* Fix for content being too tall */
            max-height: 85vh; 
            overflow-y: auto; 
            position: relative;
        }
        @keyframes slideIn { from { transform: translateY(-20px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
        .close-btn { color: #aaa; float: right; font-size: 28px; font-weight: bold; cursor: pointer; line-height: 20px; }
        .close-btn:hover { color: #333; }
        
        .bus-layout-container { background: #f8f9fa; border: 2px solid #e1e8ed; border-radius: 15px; padding: 20px; margin: 20px 0; display: flex; flex-direction: column; align-items: center; position: relative;}
        .steering-wheel { position: absolute; right: 30px; top: 15px; font-size: 24px; color: #555; font-weight: bold;}
        .door-entry { position: absolute; left: 10px; top: 30px; font-size: 14px; color: #888; border-bottom: 2px dashed #ccc; padding-bottom: 5px;}
        
        .seat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 40px; width: 100%; max-width: 350px; }
        .seat-grid > :nth-child(4n - 1) { margin-left: 30px; } 
        
        .seat { padding: 12px 5px; text-align: center; border-radius: 6px; font-weight: bold; font-size: 14px; cursor: pointer; transition: all 0.2s; user-select: none; }
        .seat.available { background: #e1e8ed; color: #333; border: 1px solid #ccc; }
        .seat.available:hover { background: #d0d7dc; transform: scale(1.05); }
        .seat.selected { background: #2ecc71; color: white; border: 1px solid #27ae60; box-shadow: 0 4px 8px rgba(46, 204, 113, 0.4); transform: scale(1.05); }
        .seat.booked { background: #e74c3c; color: white; border: 1px solid #c0392b; cursor: not-allowed; opacity: 0.6; }
        
        .legend { display: flex; justify-content: center; gap: 20px; margin-top: 20px; font-size: 14px; }
        .legend-item { display: flex; align-items: center; gap: 5px; }
        .legend-box { width: 15px; height: 15px; border-radius: 3px; }
        
        /* Sticky button that locks to the bottom of the modal so it's never hidden */
        #proceedContainer { 
            text-align: center; 
            margin-top: 20px; 
            display: none; 
            position: sticky; 
            bottom: -20px; 
            background: white; 
            padding: 15px 0; 
            box-shadow: 0 -10px 20px rgba(255,255,255,0.9);
            border-top: 1px solid #eee;
            border-radius: 8px;
            z-index: 10;
        }
        #proceedContainer button { font-size: 16px; padding: 12px 30px; background: #2ecc71; width: 100%; box-shadow: 0 4px 6px rgba(46, 204, 113, 0.3);}
        #proceedContainer button:hover { background: #27ae60; }

        .booking-form { display: none; text-align: center; padding: 20px 0; }
        .booking-form h4 { font-size: 22px; margin-bottom: 10px; color: #333; }
        .booking-form p { color: #666; margin-bottom: 20px; }
        .booking-form input { width: 80%; max-width: 300px; margin: 10px auto; display: block; font-size: 16px; padding: 15px; }
        .booking-form button { width: 80%; max-width: 300px; margin-top: 20px; font-size: 18px; padding: 15px; background: #2ecc71; }
        .booking-form button:hover { background: #27ae60; }
        /* --- MOBILE OPTIMIZATION --- */
@media (max-width: 768px) {
    .search-box { flex-direction: column; align-items: stretch; }
    .search-box input, .search-box select, .search-box button { width: 100%; margin: 5px 0; }
    .search-box strong { display: none; } /* Hide the arrow on mobile */
    
    .bus-card { flex-direction: column; text-align: center; gap: 15px; }
    .bus-card > div { width: 100%; }
    
    .seat-grid { gap: 8px; max-width: 100%; }
    .seat-grid > :nth-child(4n - 1) { margin-left: 15px; } /* Smaller aisle on mobile */
    .seat { padding: 10px 2px; font-size: 12px; }
    
    .modal-content { width: 95%; padding: 15px; margin: 5% auto; }
}
    </style>
</head>
<body>
    <div class="header">
        <h2>🚌 Passenger Booking Reservation</h2>
        <a href="/logout">Logout</a>
    </div>
    <div class="container">
        <h3>Search Available Intercity Buses</h3>
        <form onsubmit="searchBuses(event)" class="search-box">
            <select id="src" required>
                <option value="" disabled selected>Select Origin City</option>
            </select>
            
            <strong style="color: #ccc;">➔</strong>
            
            <select id="dest" required>
                <option value="" disabled selected>Select Destination</option>
            </select>
            
            <input type="date" id="date" required>
            <button type="submit">Find Buses</button>
        </form>
        <div id="results"></div>
    </div>

    <div id="seatModal" class="modal">
        <div class="modal-content">
            <span class="close-btn" onclick="closeSeatModal()">&times;</span>
            <h3 style="margin-top: 0; color: #333;" id="modalBusName">Select Your Seat</h3>
            <p style="color: #666; margin: 5px 0 15px 0;" id="modalRouteInfo"></p>
            
            <div id="layoutPhase">
                <div class="bus-layout-container">
                    <div class="door-entry">🚪 Entry</div>
                    <div class="steering-wheel">🧭 Driver</div>
                    
                    <div id="seatGridContainer" class="seat-grid">
                        </div>
                    
                    <div class="legend">
                        <div class="legend-item"><div class="legend-box" style="background:#e1e8ed; border:1px solid #ccc;"></div> Available</div>
                        <div class="legend-item"><div class="legend-box" style="background:#2ecc71;"></div> Selected</div>
                        <div class="legend-item"><div class="legend-box" style="background:#e74c3c;"></div> Booked</div>
                    </div>
                </div>

                <div id="proceedContainer">
                    <button type="button" onclick="proceedToDetails()">Confirm Seat <span id="btnSeatNum"></span></button>
                </div>
            </div>

            <div id="bookingForm" class="booking-form">
                <h4>Almost done!</h4>
                <p>Enter your details to receive your ticket on your mobile.</p>
                <input type="text" id="passName" placeholder="Passenger Full Name" required>
                <input type="tel" id="passPhone" placeholder="Mobile Number (10 digits)" required>
                
                <button type="button" id="confirmBtn" onclick="submitBooking()">Pay ₹<span id="finalFare"></span> & Send Ticket</button>
                <p style="margin-top:15px; font-size:14px;"><a href="#" onclick="goBackToSeats()" style="color:#764ba2; text-decoration:none;">← Back to Seat Selection</a></p>
            </div>
        </div>
    </div>

    <script>
        document.getElementById('date').valueAsDate = new Date();

        // 1. Fetch cities to populate dropdowns
        fetch('/api/routes')
        .then(r => r.json())
        .then(data => {
            let srcDropdown = document.getElementById('src');
            let destDropdown = document.getElementById('dest');

            if (!data || data.length === 0) {
                srcDropdown.innerHTML = `<option value="" disabled selected>⚠️ Database Empty</option>`;
                destDropdown.innerHTML = `<option value="" disabled selected>⚠️ Check Terminal</option>`;
                return;
            }

            let citySet = new Set();
            data.forEach(route => {
                citySet.add(route.source_city);
                citySet.add(route.destination_city);
            });
            
            let uniqueCities = Array.from(citySet).sort();

            uniqueCities.forEach(city => {
                srcDropdown.innerHTML += `<option value="${city}">${city}</option>`;
                destDropdown.innerHTML += `<option value="${city}">${city}</option>`;
            });
        })
        .catch(err => { console.error(err); });

        // 2. Search for active buses
        function searchBuses(e) {
            e.preventDefault();
            fetch('/api/search-buses', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    source: document.getElementById('src').value,
                    destination: document.getElementById('dest').value,
                    travel_date: document.getElementById('date').value
                })
            }).then(r=>r.json()).then(d => {
                let html = '';
                if(d.length === 0) {
                    html = '<div style="padding:30px; text-align:center; color:#777; background: #fff; border-radius: 8px; margin-top: 15px; border: 1px solid #eee;">No active buses found for this route and date.</div>';
                }
                d.forEach(b => {
                    let available = b.total_seats - b.booked_seats;
                    let seatClass = available > 10 ? 'seats-tag' : 'seats-low';
                    html += `<div class="bus-card">
                        <div class="bus-info">
                            <h4>${b.bus_name} <span style="font-size:12px; font-weight:normal; background:#eee; padding:3px 8px; border-radius:12px;">${b.bus_type}</span></h4>
                            <p><b>Route:</b> ${b.source_city} ➔ ${b.destination_city}</p>
                            <p><b>Date of Journey:</b> ${b.travel_date}</p>
                            <p class="${seatClass}">Seat Inventory: ${available} left</p>
                        </div>
                        <div style="text-align: right;">
                            <h3 style="margin:0 0 10px 0; color:#764ba2;">₹${b.base_fare}</h3>
                            <button onclick="openSeatMap(${b.schedule_id}, '${b.bus_name}', '${b.source_city} to ${b.destination_city}', ${b.base_fare})">Select Seat</button>
                        </div>
                    </div>`;
                });
                document.getElementById('results').innerHTML = html;
            });
        }

        // --- VISUAL SEAT SELECTION & BOOKING LOGIC ---
        let activeScheduleId = null;
        let activeSeatNumber = null;
        let activeFare = 0;

        function openSeatMap(sch_id, bus_name, route_str, base_fare) {
            activeScheduleId = sch_id;
            activeSeatNumber = null;
            activeFare = base_fare;
            
            // Set Titles
            document.getElementById('modalBusName').innerText = bus_name;
            document.getElementById('modalRouteInfo').innerText = route_str;
            document.getElementById('finalFare').innerText = base_fare;
            
            // Reset Views
            goBackToSeats();
            document.getElementById('proceedContainer').style.display = 'none';
            document.getElementById('seatGridContainer').innerHTML = '<p>Loading seating layout...</p>';
            document.getElementById('seatModal').style.display = 'block';

            // Fetch live booked seats
            fetch(`/api/schedules/${sch_id}/seats`)
            .then(r => r.json())
            .then(data => {
                let html = '';
                for(let i=1; i<=data.total_seats; i++) {
                    if(data.booked_seats.includes(i)) {
                        html += `<div class="seat booked">S${i}</div>`;
                    } else {
                        html += `<div class="seat available" onclick="selectVisualSeat(this, ${i})">S${i}</div>`;
                    }
                }
                document.getElementById('seatGridContainer').innerHTML = html;
            });
        }

        function closeSeatModal() {
            document.getElementById('seatModal').style.display = 'none';
        }

        function selectVisualSeat(seatElement, seatNum) {
            // Remove selection from all other seats
            document.querySelectorAll('.seat.selected').forEach(el => {
                el.classList.remove('selected');
                el.classList.add('available');
            });
            
            // Highlight this seat
            seatElement.classList.remove('available');
            seatElement.classList.add('selected');
            
            // Set variables & show the confirm button
            activeSeatNumber = seatNum;
            document.getElementById('btnSeatNum').innerText = "(S" + seatNum + ")";
            document.getElementById('proceedContainer').style.display = 'block';
        }

        // Switches view from Seat Map to Phone Number Form
        function proceedToDetails() {
            document.getElementById('layoutPhase').style.display = 'none';
            document.getElementById('bookingForm').style.display = 'block';
            document.getElementById('modalBusName').innerText = "Receive Your Ticket";
            document.getElementById('modalRouteInfo').innerText = `Seat S${activeSeatNumber} Selected`;
        }

        // Switches view back to Seat Map
        function goBackToSeats() {
            document.getElementById('layoutPhase').style.display = 'block';
            document.getElementById('bookingForm').style.display = 'none';
            document.getElementById('modalBusName').innerText = "Select Your Seat";
        }

        function submitBooking() {
            let name = document.getElementById('passName').value;
            let phone = document.getElementById('passPhone').value;
            
            if(!name || !phone) {
                alert("Please fill in your Name and Mobile Number.");
                return;
            }

            fetch('/api/bookings', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    schedule_id: activeScheduleId,
                    passenger_name: name,
                    passenger_phone: phone,
                    seat_number: activeSeatNumber
                })
            }).then(r=>r.json()).then(res => {
                if(res.success) {
                    // SUCCESS POPUP WITH SPECIFIC WORDING
                    alert(`✅ Ticket successfully booked and sent to ${phone}!\\n\\nBooking Reference: ${res.booking_id}`);
                    
                    closeSeatModal();
                    // Clear inputs
                    document.getElementById('passName').value = '';
                    document.getElementById('passPhone').value = '';
                    // Refresh the search results automatically
                    searchBuses(new Event('submit'));
                } else {
                    alert("Booking Failed: " + res.message);
                }
            });
        }
    </script>
</body>
</html>
"""

# ==========================================
# 3. DATABASE HELPERS & SEED DATA
# ==========================================
def get_db_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        print(f"Database Error: {e}")
        return None

def execute_query(query, params=None):
    conn = get_db_connection()
    if not conn: return None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        result = cursor.fetchall()
        return result
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def execute_update(query, params=None):
    conn = get_db_connection()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        last_id = cursor.lastrowid
        return last_id if last_id > 0 else True
    except Error as e:
        print(f"Update Error: {e}")
        return False
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def init_database():
    conn = get_db_connection()
    if not conn:
        print("Cannot connect to MySQL. Check credentials!")
        return False
    try:
        cursor = conn.cursor()
        
        # 1. Create Tables Safely
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS buses (
                bus_id INT PRIMARY KEY AUTO_INCREMENT,
                bus_name VARCHAR(100) NOT NULL,
                bus_number VARCHAR(20) NOT NULL UNIQUE,
                bus_type VARCHAR(50) NOT NULL,
                total_seats INT NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS routes (
                route_id INT PRIMARY KEY AUTO_INCREMENT,
                route_name VARCHAR(100) NOT NULL UNIQUE,
                source_city VARCHAR(50) NOT NULL,
                destination_city VARCHAR(50) NOT NULL,
                distance_km INT NOT NULL,
                base_fare DECIMAL(10, 2) NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bus_schedules (
                schedule_id INT PRIMARY KEY AUTO_INCREMENT,
                bus_id INT NOT NULL,
                route_id INT NOT NULL,
                travel_date DATE NOT NULL,
                available_seats INT NOT NULL,
                FOREIGN KEY (bus_id) REFERENCES buses(bus_id),
                FOREIGN KEY (route_id) REFERENCES routes(route_id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id INT PRIMARY KEY AUTO_INCREMENT,
                schedule_id INT NOT NULL,
                passenger_name VARCHAR(100) NOT NULL,
                passenger_phone VARCHAR(15) NOT NULL,
                seat_number INT NOT NULL,
                fare DECIMAL(10, 2) NOT NULL,
                FOREIGN KEY (schedule_id) REFERENCES bus_schedules(schedule_id)
            )
        """)
        conn.commit()

        # 2. Seed Network Hub Routes
        cursor.execute("SELECT COUNT(*) FROM routes")
        if cursor.fetchone()[0] == 0:
            pan_india_routes = [
                ("HYD-BLR-01", "Hyderabad", "Bengaluru", 570, 1450.00),
                ("DEL-JAI-02", "Delhi", "Jaipur", 270, 680.00),
                ("BOM-PNQ-03", "Mumbai", "Pune", 150, 450.00),
                ("MAA-BLR-04", "Chennai", "Bengaluru", 350, 890.00),
                ("HYD-VJA-05", "Hyderabad", "Vijayawada", 275, 700.00),
                ("DEL-SML-06", "Delhi", "Shimla", 340, 850.00),
                ("PNQ-GOA-07", "Pune", "Panaji", 380, 1100.00),
                ("DEL-BWL-08", "Delhi", "Bawal", 100, 250.00),
                ("MAA-PDY-09", "Chennai", "Puducherry", 150, 400.00),
                ("EKT-DIS-10", "Ekta Nagar", "Disa", 350, 800.00),
                ("DEL-GOA-11", "Delhi", "Panaji", 1900, 3500.00),
                ("SEC-MBD-12", "Secunderabad", "Mahabubabad", 210, 500.00),
                ("MBD-NDK-13", "Mahabubabad", "Nadikude", 140, 350.00),
                ("SEC-BBI-14", "Secunderabad", "Bhubaneswar", 1050, 2200.00)
            ]
            cursor.executemany("INSERT INTO routes (route_name, source_city, destination_city, distance_km, base_fare) VALUES (%s, %s, %s, %s, %s)", pan_india_routes)
            conn.commit()

        # 3. Seed Regional Operators
        cursor.execute("SELECT COUNT(*) FROM buses")
        if cursor.fetchone()[0] == 0:
            fleet_partners = [
                ("OSRTC", "OD 02 X 1122", "Non-AC Seater", 40),
                ("Kadamba Transport", "GA 03 Y 4455", "AC Semi-Sleeper", 40),
                ("Himachal Roadways", "HP 01 Z 9988", "AC Sleeper", 40),
                ("Pondicherry Transport", "PY 01 A 1234", "AC Semi-Sleeper", 40),
                ("GSRTC", "GJ 01 B 5678", "Non-AC Seater", 40),
                ("Haryana Roadways", "HR 05 C 9012", "Non-AC Seater", 40),
                ("SRS Travels", "KA 01 F 9988", "AC Sleeper", 40),
                ("Orange Tours", "TS 09 UA 4321", "AC Multi-Axle", 40)
            ]
            cursor.executemany("INSERT INTO buses (bus_name, bus_number, bus_type, total_seats) VALUES (%s, %s, %s, %s)", fleet_partners)
            conn.commit()

        # 4. Auto-Generate Deployments for Today & Tomorrow
        cursor.execute("SELECT COUNT(*) FROM bus_schedules")
        if cursor.fetchone()[0] == 0:
            today_str = datetime.now().strftime('%Y-%m-%d')
            tomorrow_str = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            
            sample_schedules = [
                (1, 14, today_str, 40),  
                (2, 7, today_str, 40),   
                (3, 6, today_str, 40),   
                (4, 9, today_str, 40),   
                (5, 10, today_str, 40),  
                (6, 8, tomorrow_str, 40),
                (1, 12, tomorrow_str, 40),
                (2, 13, tomorrow_str, 40),
                (7, 1, today_str, 40),   
                (8, 2, tomorrow_str, 40) 
            ]
            cursor.executemany("INSERT INTO bus_schedules (bus_id, route_id, travel_date, available_seats) VALUES (%s, %s, %s, %s)", sample_schedules)
            conn.commit()

        return True
    except Error as e:
        print(f"Initialization Error: {e}")
        return False
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# ==========================================
# 4. APP ROUTES
# ==========================================

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        role = request.form.get('role')
        
        if role == 'admin' and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['role'] = 'admin'
            return redirect('/admin')
        elif role == 'passenger':
            session['logged_in'] = True
            session['role'] = 'passenger'
            return redirect('/passenger')
        else:
            return render_template_string(LOGIN_TEMPLATE, error="Invalid admin password")
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin': return redirect('/login')
    return render_template_string(ADMIN_TEMPLATE)

@app.route('/passenger')
def passenger_dashboard():
    if session.get('role') != 'passenger': return redirect('/login')
    return render_template_string(PASSENGER_TEMPLATE)

# --- APIs ---
@app.route('/api/buses', methods=['GET', 'POST'])
def manage_buses():
    if request.method == 'GET':
        return jsonify(execute_query("SELECT * FROM buses ORDER BY bus_id DESC") or [])
    
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    data = request.json
    execute_update("INSERT INTO buses (bus_name, bus_number, bus_type, total_seats) VALUES (%s, %s, %s, %s)",
                   (data['bus_name'], data['bus_number'], data['bus_type'], data['total_seats']))
    return jsonify({'success': True})

@app.route('/api/routes', methods=['GET', 'POST'])
def manage_routes():
    if request.method == 'GET':
        return jsonify(execute_query("SELECT * FROM routes ORDER BY route_id DESC") or [])
    
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    data = request.json
    execute_update("INSERT INTO routes (route_name, source_city, destination_city, distance_km, base_fare) VALUES (%s, %s, %s, %s, %s)",
                   (data['route_name'], data['source_city'], destination_city, data['distance_km'], data['base_fare']))
    return jsonify({'success': True})

@app.route('/api/schedules', methods=['GET', 'POST'])
def manage_schedules():
    if request.method == 'GET':
        query = """SELECT bs.*, b.bus_name, b.bus_type, r.route_name 
                   FROM bus_schedules bs 
                   JOIN buses b ON bs.bus_id = b.bus_id 
                   JOIN routes r ON bs.route_id = r.route_id"""
        res = execute_query(query) or []
        for r in res:
            if 'travel_date' in r: r['travel_date'] = str(r['travel_date'])
        return jsonify(res)
    
    if session.get('role') != 'admin': return jsonify({'error': 'Unauthorized'}), 403
    data = request.json
    bus = execute_query("SELECT total_seats FROM buses WHERE bus_id=%s", (data['bus_id'],))
    if not bus: return jsonify({'success': False})
    
    execute_update("INSERT INTO bus_schedules (bus_id, route_id, travel_date, available_seats) VALUES (%s, %s, %s, %s)",
                   (data['bus_id'], data['route_id'], data['travel_date'], bus[0]['total_seats']))
    return jsonify({'success': True})

@app.route('/api/search-buses', methods=['POST'])
def search_buses():
    data = request.json
    query = """SELECT bs.*, b.bus_name, b.bus_type, b.total_seats,
                      r.route_name, r.source_city, r.destination_city, r.base_fare,
                      (SELECT COUNT(*) FROM bookings WHERE schedule_id=bs.schedule_id) as booked_seats
               FROM bus_schedules bs
               JOIN buses b ON bs.bus_id = b.bus_id
               JOIN routes r ON bs.route_id = r.route_id
               WHERE r.source_city LIKE %s AND r.destination_city LIKE %s AND bs.travel_date = %s"""
    result = execute_query(query, (f"%{data['source']}%", f"%{data['destination']}%", data['travel_date']))
    
    if result:
        for row in result:
            if 'travel_date' in row and row['travel_date']:
                row['travel_date'] = str(row['travel_date'])
    return jsonify(result or [])

@app.route('/api/schedules/<int:schedule_id>/seats', methods=['GET'])
def get_booked_seats(schedule_id):
    bus_info = execute_query("""
        SELECT b.total_seats 
        FROM bus_schedules bs 
        JOIN buses b ON bs.bus_id = b.bus_id 
        WHERE bs.schedule_id = %s
    """, (schedule_id,))
    
    if not bus_info: return jsonify({'error': 'Schedule not found'}), 404

    booked_data = execute_query("SELECT seat_number FROM bookings WHERE schedule_id = %s", (schedule_id,))
    booked_seats = [b['seat_number'] for b in (booked_data or [])]

    return jsonify({
        'total_seats': bus_info[0]['total_seats'],
        'booked_seats': booked_seats
    })

@app.route('/api/bookings', methods=['POST'])
def book_ticket():
    data = request.json
    schedule = execute_query("SELECT r.base_fare FROM bus_schedules bs JOIN routes r ON bs.route_id = r.route_id WHERE bs.schedule_id=%s", (data['schedule_id'],))
    if not schedule: return jsonify({'success': False, 'message': 'Active schedule sequence not found'})
    
    existing = execute_query("SELECT booking_id FROM bookings WHERE schedule_id=%s AND seat_number=%s", (data['schedule_id'], data['seat_number']))
    if existing: return jsonify({'success': False, 'message': 'Sorry, this seat was just booked by someone else!'})

    booking_id = execute_update("""INSERT INTO bookings (schedule_id, passenger_name, passenger_phone, seat_number, fare) 
                                   VALUES (%s, %s, %s, %s, %s)""", 
                                (data['schedule_id'], data['passenger_name'], data['passenger_phone'], data['seat_number'], schedule[0]['base_fare']))
    
    execute_update("UPDATE bus_schedules SET available_seats = available_seats - 1 WHERE schedule_id=%s", (data['schedule_id'],))
    return jsonify({'success': True, 'booking_id': booking_id})

if __name__ == '__main__':
    print("=" * 70)
    print("INITIALIZING DATABASE WITH ALL-INDIA ROUTES...")
    init_database()
    print("\n[✓] DATABASE READY!")
    print("\n📍 Open browser at: http://localhost:5000")
    print("=" * 70)
    app.run(debug=True, port=5000)