import { useEffect, useState } from "react";
import { GoogleLogin } from "@react-oauth/google";
import "./App.css";

function App() {
  const [page, setPage] = useState("Dashboard");
  const [loggedIn, setLoggedIn] = useState(false);
  const [userRole, setUserRole] = useState(localStorage.getItem("user_role"));
  const menu = userRole === "buyer"
    ? [
        "Dashboard",
        "Market Intelligence",
        "Buyer Demands",
        "Profile",
      ]
    : [
        "Dashboard",
        "Market Intelligence",
        "Sell / Hold",
        "My Produce",
        "Buyer Demands",
        "Profile",
      ];
  if (!loggedIn) {
    return (
      <Login
        onLogin={(role) => {
          setUserRole(role);
          setLoggedIn(true);
        }}
      />
    );
  }
console.log("Logged in role:", userRole);

  return (
    <div className="app">
      {/* SIDEBAR */}
      <aside className="sidebar">
        <div className="logo">
          <div className="logo-mark">LH</div>
          <div>
            <h2>LinkHarvest</h2>
            <span>Smart Market Linkage</span>
          </div>
        </div>

        <nav className="nav">
          {menu.map((item) => (
            <button
              key={item}
              className={page === item ? "nav-button active" : "nav-button"}
              onClick={() => setPage(item)}
            >
              {item}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="user-mini">
            <div className="avatar">{userRole === "buyer" ? "B" : "F"}</div><div><strong>{userRole === "buyer" ? "Buyer" : "Farmer"}</strong><span>Verified Account</span>
            </div>
          </div>
        </div>
      </aside>

      {/* MAIN */}
      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">LINKHARVEST</p>
            <h1>{page}</h1>
          </div>

          <div className="top-actions">
            <button className="notification">🔔</button>
            <div className="profile">
              <div className="avatar">{userRole === "buyer" ? "B" : "F"}</div><div><strong>{userRole === "buyer" ? "Buyer" : "Farmer"}</strong><span>{userRole === "buyer" ? "Buyer Account" : "Andhra Pradesh"}</span>
              </div>
            </div>
          </div>
        </header>

        {page === "Dashboard" && (userRole === "buyer" ? <BuyerDashboard setPage={setPage} /> : <Dashboard setPage={setPage} />)}
        {page === "Market Intelligence" && <Market />}
        {page === "Sell / Hold" && <Decision />}
        {page === "My Produce" && <Produce />}
        {page === "Buyer Demands" && <Demands />}
        {page === "Profile" && <Profile />}
      </main>
    </div>
  );
}

/* DASHBOARD */

function Dashboard({ setPage }) {
  return (
    <>
      <section className="market-banner">
        <div>
          <span className="label">TODAY'S MARKET</span>
          <h2>Tomato</h2>
          <p>Current average market price</p>
        </div>
        <div className="price">
          <strong>?2,850</strong>
          <span>/ quintal</span>
        </div>
      </section>

      <section className="stats-grid">
        <Stat title="TOTAL PRODUCE" value="18 Q" text="Available quantity" />
        <Stat title="ACTIVE LISTINGS" value="3" text="Currently listed" />
        <Stat title="INTERESTED BUYERS" value="7" text="Buyer enquiries" />
        <Stat title="MARKET TREND" value="+8%" text="This week" />
      </section>

      <section className="content-grid">
        <div className="card">
          <span className="card-label">QUICK ACTIONS</span>
          <h2>Manage your produce</h2>

          <button
            className="action-btn"
            onClick={() => setPage("My Produce")}
          >
            Add Produce
          </button>

          <button
            className="action-btn"
            onClick={() => setPage("Buyer Demands")}
          >
            Buyer Demands
          </button>
        </div>

        <div className="card">
          <span className="card-label">MARKET INTELLIGENCE</span>
          <h2>Track crop prices</h2>
          <p>Monitor current market prices and trends.</p>

          <button
            className="secondary-btn"
            onClick={() => setPage("Market Intelligence")}
          >
            View Market Intelligence
          </button>
        </div>
      </section>
    </>
  );
}

function BuyerDashboard({ setPage }) {
  return (
    <>
      <section className="market-banner">
        <div>
          <span className="label">BUYER MARKETPLACE</span>
          <h2>Find fresh produce</h2>
          <p>Connect with verified farmers and available produce.</p>
        </div>
      </section>

      <section className="stats-grid">
        <Stat title="ACTIVE DEMANDS" value="3" text="Your requirements" />
        <Stat title="AVAILABLE PRODUCE" value="18 Q" text="From farmers" />
        <Stat title="VERIFIED FARMERS" value="12" text="Trusted suppliers" />
        <Stat title="PENDING OFFERS" value="5" text="Offers to review" />
      </section>

      <section className="content-grid">
        <div className="card">
          <span className="card-label">BUYER ACTIONS</span>
          <h2>Manage your market needs</h2>

          <button
            className="primary-btn"
            onClick={() => setPage("Buyer Demands")}
          >
            View Buyer Demands
          </button>
        </div>

        <div className="card">
          <span className="card-label">MARKET INTELLIGENCE</span>
          <h2>Track crop prices</h2>
          <p>Monitor current market prices before purchasing.</p>

          <button
            className="secondary-btn"
            onClick={() => setPage("Market Intelligence")}
          >
            View Market Intelligence
          </button>
        </div>
      </section>
    </>
  );
}

/* MARKET */

function Market() {
  const [period, setPeriod] = useState(7);
  const [marketData, setMarketData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(
      "http://127.0.0.1:8000/market/analysis/Tomato?market=Palamaner%20APMC&location=Andhra%20Pradesh"
    )
      .then((response) => {
        if (!response.ok) {
          throw new Error("Failed to load market data");
        }
        return response.json();
      })
      .then((data) => {
        setMarketData(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError("Unable to load market data");
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="market-page">
        <div className="card">
          <h2>Loading market intelligence...</h2>
          <p>Fetching the latest Agmarknet market data.</p>
        </div>
      </div>
    );
  }

  if (error || !marketData) {
    return (
      <div className="market-page">
        <div className="card">
          <h2>Market data unavailable</h2>
          <p>{error || "No market data found."}</p>
        </div>
      </div>
    );
  }

  const periodData =
    period === 7
      ? marketData.seven_day
      : period === 30
      ? marketData.thirty_day
      : marketData.ninety_day;

  const history = marketData.price_history || [];

  const filteredHistory = history.slice(-period);

  const prices = filteredHistory.map((item) => item.price);

  const minPrice = Math.min(...prices);
  const maxPrice = Math.max(...prices);

  const chartMin = Math.floor((minPrice - 200) / 100) * 100;
  const chartMax = Math.ceil((maxPrice + 200) / 100) * 100;

  const chartRange = chartMax - chartMin || 1;

  const points = filteredHistory
    .map((item, index) => {
      const x =
        filteredHistory.length === 1
          ? 350
          : (index / (filteredHistory.length - 1)) * 700;

      const y =
        250 -
        ((item.price - chartMin) / chartRange) * 220;

      return `${x},${y}`;
    })
    .join(" ");

  const areaPoints = `${points} 700,260 0,260`;

  const firstPrice = filteredHistory[0]?.price || 0;
  const lastPrice = filteredHistory[filteredHistory.length - 1]?.price || 0;

  let periodTrend = "Stable";
  if (lastPrice > firstPrice) {
    periodTrend = "Rising";
  } else if (lastPrice < firstPrice) {
    periodTrend = "Falling";
  }

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-IN", {
      month: "short",
      day: "numeric",
    });
  };

  return (
    <div className="market-page">

      {/* Crop selector */}
      <div className="market-toolbar">
        <div>
          <span className="card-label">MARKET INTELLIGENCE</span>
          <h2>Understand the market before you sell</h2>
          <p>
            Track prices, market movement and trends to make better selling
            decisions.
          </p>
        </div>

        <div className="crop-selector">
          <label>Crop</label>
          <select>
            <option>Tomato</option>
            <option>Potato</option>
            <option>Onion</option>
            <option>Chilli</option>
          </select>
        </div>
      </div>

      {/* Market stats */}
      <section className="market-stats">
        <Stat
          title="CURRENT PRICE"
          value={`₹${marketData.current_price.toLocaleString("en-IN")}`}
          text="Per quintal"
        />

        <Stat
          title="7 DAY AVERAGE"
          value={`₹${marketData.seven_day.average?.toLocaleString("en-IN") || "—"}`}
          text="Average market price"
        />

        <Stat
          title="30 DAY AVERAGE"
          value={`₹${marketData.thirty_day.average?.toLocaleString("en-IN") || "—"}`}
          text="Average market price"
        />

        <Stat
          title="MARKET TREND"
          value={
            marketData.price_trend === "increasing"
              ? "↑ Rising"
              : marketData.price_trend === "decreasing"
              ? "↓ Falling"
              : "→ Stable"
          }
          text="Based on recent prices"
        />
      </section>

      {/* Chart */}
      <div className="card market-analysis-card">
        <div className="section-heading">
          <div>
            <span className="card-label">PRICE HISTORY</span>
            <h2>Tomato price movement</h2>
          </div>

          <div className="period-buttons">
            {[7, 30, 90].map((days) => (
              <button
                key={days}
                className={period === days ? "selected" : ""}
                onClick={() => setPeriod(days)}
              >
                {days} Days
              </button>
            ))}
          </div>
        </div>

        <div className="analysis-chart">
          <div className="y-axis">
            <span>₹{chartMax.toLocaleString("en-IN")}</span>
            <span>
              ₹{Math.round(chartMin + chartRange * 0.75).toLocaleString("en-IN")}
            </span>
            <span>
              ₹{Math.round(chartMin + chartRange * 0.5).toLocaleString("en-IN")}
            </span>
            <span>
              ₹{Math.round(chartMin + chartRange * 0.25).toLocaleString("en-IN")}
            </span>
            <span>₹{chartMin.toLocaleString("en-IN")}</span>
          </div>

          <div className="chart-area">
            <div className="grid-line line-1"></div>
            <div className="grid-line line-2"></div>
            <div className="grid-line line-3"></div>
            <div className="grid-line line-4"></div>

            <svg
              viewBox="0 0 700 260"
              preserveAspectRatio="none"
              className="market-svg"
            >
              <polyline
                points={points}
                fill="none"
                stroke="currentColor"
                strokeWidth="5"
                strokeLinecap="round"
                strokeLinejoin="round"
              />

              <polyline
                points={areaPoints}
                fill="currentColor"
                opacity="0.07"
                stroke="none"
              />

              {filteredHistory.length > 0 && (
                <circle
                  cx={
                    filteredHistory.length === 1
                      ? 350
                      : 700
                  }
                  cy={
                    250 -
                    ((lastPrice - chartMin) / chartRange) * 220
                  }
                  r="7"
                  fill="currentColor"
                />
              )}
            </svg>

            <div className="x-axis">
              {filteredHistory
                .filter((_, index) => {
                  if (period === 7) return true;
                  if (period === 30) return index % 5 === 0;
                  return index % 15 === 0;
                })
                .map((item) => (
                  <span key={item.date}>
                    {formatDate(item.date)}
                  </span>
                ))}
            </div>
          </div>
        </div>

        <div style={{ marginTop: "12px", fontSize: "13px", opacity: 0.7 }}>
          Showing real Agmarknet prices for Palamaner APMC, Andhra Pradesh
        </div>
      </div>

      {/* Insights */}
      <section className="insights-grid">

        <div className="card insight-card">
          <div className="insight-icon">↗</div>
          <div>
            <span className="card-label">PRICE TREND</span>
            <h3>
              {periodTrend === "Rising"
                ? "Prices are rising"
                : periodTrend === "Falling"
                ? "Prices are falling"
                : "Prices are stable"}
            </h3>
            <p>
              Based on the selected {period}-day price history.
            </p>
          </div>
        </div>

        <div className="card insight-card">
          <div className="insight-icon">◈</div>
          <div>
            <span className="card-label">VOLATILITY</span>
            <h3>
              ₹{periodData.volatility?.toLocaleString("en-IN") || "—"}
            </h3>
            <p>
              Price volatility during the selected {period}-day period.
            </p>
          </div>
        </div>

        <div className="card insight-card">
          <div className="insight-icon">▣</div>
          <div>
            <span className="card-label">MARKET ARRIVALS</span>
            <h3>
              {marketData.market_arrivals.average_90_day
                ? `${marketData.market_arrivals.average_90_day.toLocaleString("en-IN")} Q`
                : "—"}
            </h3>
            <p>
              Average market arrivals recorded over the last 90 days.
            </p>
          </div>
        </div>

      </section>
    </div>
  );
}

/* DECISION */

function Decision() {
  return (
    <div className="decision-page">

      {/* Recommendation */}
      <div className="card decision-hero">
        <div className="decision-hero-top">
          <div>
            <span className="card-label">LINKHARVEST DECISION ENGINE</span>
            <h2>Should you sell today?</h2>
            <p>
              Our analysis combines market movement and recent price behaviour
              to help you choose a better selling time.
            </p>
          </div>

          <div className="ai-badge">AI INSIGHT</div>
        </div>

        <div className="recommendation">
          <div className="recommendation-icon">↑</div>

          <div>
            <span className="card-label">RECOMMENDED ACTION</span>
            <h1>HOLD FOR 5 DAYS</h1>
            <p>
              Current market conditions indicate a possible price increase.
            </p>
          </div>
        </div>
      </div>

      {/* Forecast */}
      <section className="decision-stats">
        <div className="card decision-stat">
          <span className="card-label">CURRENT PRICE</span>
          <strong>₹2,850</strong>
          <span>per quintal</span>
        </div>

        <div className="decision-stat-arrow">→</div>

        <div className="card decision-stat">
          <span className="card-label">EXPECTED PRICE</span>
          <strong>₹3,150</strong>
          <span>in 5 days</span>
        </div>

        <div className="card decision-stat gain">
          <span className="card-label">POSSIBLE GAIN</span>
          <strong>+₹300</strong>
          <span>per quintal</span>
        </div>
      </section>

      {/* Analysis */}
      <section className="decision-columns">

        <div className="card">
          <span className="card-label">WHY HOLD?</span>
          <h2>Market signals</h2>

          <div className="signal">
            <div className="signal-icon">↗</div>
            <div>
              <strong>Price trend</strong>
              <p>Prices have been moving upward recently.</p>
            </div>
            <span className="signal-positive">Positive</span>
          </div>

          <div className="signal">
            <div className="signal-icon">◈</div>
            <div>
              <strong>Market volatility</strong>
              <p>Price movement is currently moderate.</p>
            </div>
            <span className="signal-neutral">Moderate</span>
          </div>

          <div className="signal">
            <div className="signal-icon">▣</div>
            <div>
              <strong>Market arrivals</strong>
              <p>Current arrivals are not showing excessive supply.</p>
            </div>
            <span className="signal-positive">Favourable</span>
          </div>
        </div>

        <div className="card">
          <span className="card-label">PRICE OUTLOOK</span>
          <h2>Expected movement</h2>

          <div className="outlook-chart">
            <div className="outlook-price current-price">
              ₹2,850
            </div>

            <div className="outlook-line">
              <div className="outlook-dot"></div>
              <div className="outlook-dot"></div>
              <div className="outlook-dot"></div>
              <div className="outlook-dot"></div>
              <div className="outlook-dot final"></div>
            </div>

            <div className="outlook-price expected-price">
              ₹3,150
            </div>
          </div>

          <div className="outlook-days">
            <span>Today</span>
            <span>+2 Days</span>
            <span>+3 Days</span>
            <span>+5 Days</span>
          </div>
        </div>

      </section>

      {/* Warning */}
      <div className="decision-note">
        <strong>Important:</strong>
        <span>
          This is a market-based recommendation, not a guaranteed future price.
          Actual prices can change due to supply, demand, weather and other
          market conditions.
        </span>
      </div>

    </div>
  );
}
/* PRODUCE */

function Produce() {
  const [showForm, setShowForm] = useState(false);
  const [crops, setCrops] = useState([]);

 const [produceForm, setProduceForm] = useState({
  crop: "",
  variety: "",
  quantity: "",
  location: "",
  expected_harvest_date: "",
  expected_quality: "",
  available_quantity: "",
  held_quantity: "",
  desired_selling_price: ""
});
useEffect(() => {
  const fetchCrops = async () => {
    try {
      const token = localStorage.getItem("access_token");

      const response = await fetch("http://127.0.0.1:8000/crops", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();
    console.log("LOGIN RESPONSE:", data);

      if (response.ok) {
        setCrops(data);
      }
    } catch (error) {
      console.error(error);
    }
  };

  fetchCrops();
}, []);

const addProduce = async () => {
  try {
    const token = localStorage.getItem("access_token");

    const response = await fetch("http://127.0.0.1:8000/crops", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        crop: produceForm.crop,
        variety: produceForm.variety || null,
        quantity: Number(produceForm.quantity),
        expected_harvest_date:
          produceForm.expected_harvest_date || null,
        crop_stage: null,
        location: produceForm.location,
        expected_quality: produceForm.expected_quality || null,
        available_quantity: Number(produceForm.available_quantity),
        held_quantity: Number(produceForm.held_quantity),
        desired_selling_price:
          produceForm.desired_selling_price
            ? Number(produceForm.desired_selling_price)
            : null,
      }),
    });

    const data = await response.json();
    console.log("LOGIN RESPONSE:", data);

    if (!response.ok) {
      alert(data.detail || "Failed to add produce");
      return;
    }

    alert("Produce added successfully!");
     
    setCrops((prev) => [...prev, data]);

    setShowForm(false);

    setProduceForm({
      crop: "",
      variety: "",
      quantity: "",
      location: "",
      expected_harvest_date: "",
      expected_quality: "",
      available_quantity: "",
      held_quantity: "",
      desired_selling_price: "",
    });

  } catch (error) {
    console.error(error);
    alert("Unable to connect to LinkHarvest backend");
  }
};

return(
    <div className="produce-page">

      <div className="produce-header">
        <div>
          <span className="card-label">MY PRODUCE</span>
          <h2>Manage your harvest</h2>
          <p>Add and manage the produce you want to sell.</p>
        </div>

        <button
          className="primary-btn add-btn"
          onClick={() => setShowForm(!showForm)}
        >
          +Add Produce
         </button>
      </div>
  {crops.length > 0 && (
  <div className="card produce-list">
    <div className="produce-list-header">
      <div>
        <span className="card-label">YOUR LISTINGS</span>
        <h3>Available produce</h3>
      </div>

      <span className="listing-count">
        {crops.length} {crops.length === 1 ? "listing" : "listings"}
      </span>
    </div>

    <div className="produce-items">
      {crops.map((crop) => (
        <div className="produce-item" key={crop.id}>

          <div className="produce-icon">
            {crop.crop?.toLowerCase().includes("tomato")
              ? "🍅"
              : crop.crop?.toLowerCase().includes("chilli")
              ? "🌶️"
              : crop.crop?.toLowerCase().includes("potato")
              ? "🥔"
              : "🌱"}
          </div>

          <div className="produce-info">
            <h4>
              {crop.crop}
              {crop.variety ? ` — ${crop.variety}` : ""}
            </h4>

            <p>
              {Number(crop.quantity) / 100} Quintals • {crop.location}
            </p>

            <span>
              {crop.expected_harvest_date
                ? `Harvest: ${crop.expected_harvest_date}`
                : "Ready for sale"}
            </span>
          </div>

          <div className="produce-price">
            {crop.desired_selling_price
              ? `₹${Number(crop.desired_selling_price) * 100}`
              : "Price N/A"}
            <span>per quintal</span>
          </div>

          <div className="produce-status">
            <span>Active</span>
          </div>

          <div className="produce-menu">
            •••
          </div>

        </div>
      ))}
    </div>
  </div>
)}
 {showForm && (
  <div className="card add-produce-form">
    <h3>Add a new produce listing</h3>
    <p>
      Tell buyers what you have available, including crop, quantity,
      location and expected price.
    </p>

    <div className="form-group">
      <label>CROP</label>
      <input
  type="text"
  placeholder="e.g. Tomato"
  value={produceForm.crop}
  onChange={(e) =>
    setProduceForm({ ...produceForm, crop: e.target.value })
  }
/>
    </div>

    <div className="form-group">
      <label>VARIETY</label>
      <input
  type="text"
  placeholder="e.g. Hybrid"
  value={produceForm.variety}
  onChange={(e) =>
    setProduceForm({ ...produceForm, variety: e.target.value })
  }
/>
    </div>

    <div className="form-group">
      <label>QUANTITY (KG)</label>
      <input
  type="number"
  placeholder="e.g. 1000"
  value={produceForm.quantity}
  onChange={(e) =>
    setProduceForm({ ...produceForm, quantity: e.target.value })
  }
/>
    </div>

    <div className="form-group">
      <label>LOCATION</label>
      <input
  type="text"
  placeholder="e.g. Vijayawada"
  value={produceForm.location}
  onChange={(e) =>
    setProduceForm({ ...produceForm, location: e.target.value })
  }
/>
    </div>

    <div className="form-group">
      <label>EXPECTED HARVEST DATE</label>
     <input
  type="date"
  value={produceForm.expected_harvest_date}
  onChange={(e) =>
    setProduceForm({
      ...produceForm,
      expected_harvest_date: e.target.value
    })
  }
/>
    </div>

    <div className="form-group">
      <label>EXPECTED QUALITY</label>
      <input
  type="text"
  placeholder="e.g. Grade A"
  value={produceForm.expected_quality}
  onChange={(e) =>
    setProduceForm({ ...produceForm, expected_quality: e.target.value })
  }
/>
    </div>

    <div className="form-group">
      <label>AVAILABLE QUANTITY (KG)</label>
     <input
  type="number"
  placeholder="e.g. 800"
  value={produceForm.available_quantity}
  onChange={(e) =>
    setProduceForm({
      ...produceForm,
      available_quantity: e.target.value
    })
  }
/>
    </div>

    <div className="form-group">
      <label>HELD QUANTITY (KG)</label>
     <input
  type="number"
  placeholder="e.g. 200"
  value={produceForm.held_quantity}
  onChange={(e) =>
    setProduceForm({
      ...produceForm,
      held_quantity: e.target.value
    })
  }
/>
    </div>

    <div className="form-group">
      <label>DESIRED SELLING PRICE (₹/KG)</label>
     <input
  type="number"
  placeholder="e.g. 30"
  value={produceForm.desired_selling_price}
  onChange={(e) =>
    setProduceForm({
      ...produceForm,
      desired_selling_price: e.target.value
    })
  }
/> 
    </div>

    <div>
      <button
  className="primary-btn"
  onClick={addProduce}
>
  Add Produce
</button>

      <button
        className="secondary-btn"
        onClick={() => setShowForm(false)}
      >
        Cancel
      </button>
    </div>
  </div>
)}
      <section className="produce-stats">
        <Stat title="TOTAL PRODUCE" value="18 Q" text="Available quantity" />
        <Stat title="ACTIVE LISTINGS" value="3" text="Currently listed" />
        <Stat title="INTERESTED BUYERS" value="7" text="Buyer enquiries" />
      </section>

      <div className="card produce-list-card">
        <div className="section-heading">
          <div>
            <span className="card-label">YOUR LISTINGS</span>
            <h2>Available produce</h2>
          </div>

          <span className="listing-count">3 listings</span>
        </div>

        <div className="produce-list">

          <div className="produce-row">
            <div className="produce-photo">🍅</div>

            <div className="produce-details">
              <strong>Fresh Tomato</strong>
              <span>10 Quintals • Guntur</span>
              <small>Harvested recently</small>
            </div>

            <div className="produce-price">
              <strong>₹2,850</strong>
              <span>per quintal</span>
            </div>

            <span className="status-active">Active</span>

            <button className="more-btn">•••</button>
          </div>

          <div className="produce-row">
            <div className="produce-photo">🌶️</div>

            <div className="produce-details">
              <strong>Green Chilli</strong>
              <span>5 Quintals • Guntur</span>
              <small>Ready for sale</small>
            </div>

            <div className="produce-price">
              <strong>₹5,200</strong>
              <span>per quintal</span>
            </div>

            <span className="status-active">Active</span>

            <button className="more-btn">•••</button>
          </div>

          <div className="produce-row">
            <div className="produce-photo">🥔</div>

            <div className="produce-details">
              <strong>Potato</strong>
              <span>3 Quintals • Guntur</span>
              <small>Ready for sale</small>
            </div>

            <div className="produce-price">
              <strong>₹2,100</strong>
              <span>per quintal</span>
            </div>

            <span className="status-active">Active</span>

            <button className="more-btn">•••</button>
          </div>

        </div>
      </div>

      <div className="card add-produce-card">
        <div className="add-icon">＋</div>

        <div>
          <h3>Add a new produce listing</h3>
          <p>
            Tell buyers what you have available, including crop, quantity,
            location and expected price.
          </p>
        </div>

        <button className="secondary-btn">
          Add Produce →
        </button>
      </div>

    </div>
  );
}

/* DEMANDS */

function Demands() {
  return (
    <div className="demands-page">

      <div className="produce-header">
        <div>
          <span className="card-label">BUYER MARKETPLACE</span>
          <h2>Find buyers for your produce</h2>
          <p>Explore active requirements from verified buyers.</p>
        </div>

        <button className="primary-btn add-btn">
          + Post Your Produce
        </button>
      </div>

      <div className="demand-filters">
        <button className="filter-active">All Demands</button>
        <button>Tomato</button>
        <button>Chilli</button>
        <button>Potato</button>
        <button>Nearby</button>
      </div>

      <div className="demand-grid">

        <DemandCard
          company="FreshMart Retail"
          location="Guntur"
          crop="Tomato"
          quantity="10 Quintals"
          price="₹2,900 / Q"
          date="Required by Sep 5"
        />

        <DemandCard
          company="Agro Foods"
          location="Vijayawada"
          crop="Tomato"
          quantity="25 Quintals"
          price="₹3,000 / Q"
          date="Required by Sep 6"
        />

        <DemandCard
          company="Retail Chain"
          location="Hyderabad"
          crop="Tomato"
          quantity="40 Quintals"
          price="₹3,050 / Q"
          date="Required by Sep 7"
        />

        <DemandCard
          company="Hotel Supply Group"
          location="Hyderabad"
          crop="Green Chilli"
          quantity="15 Quintals"
          price="₹5,400 / Q"
          date="Required by Sep 4"
        />

      </div>
    </div>
  );
}

function DemandCard({ company, location, crop, quantity, price, date }) {
  return (
    <div className="card demand-card">

      <div className="demand-top">
        <div className="buyer-icon">
          {company[0]}
        </div>

        <span className="verified">Verified Buyer</span>
      </div>

      <h3>{company}</h3>

      <span className="demand-location">
        📍 {location}
      </span>

      <div className="demand-details">

        <div>
          <span>CROP</span>
          <strong>{crop}</strong>
        </div>

        <div>
          <span>QUANTITY</span>
          <strong>{quantity}</strong>
        </div>

        <div>
          <span>OFFER</span>
          <strong>{price}</strong>
        </div>

      </div>

      <div className="demand-footer">
        <span>{date}</span>
        <button>View Demand →</button>
      </div>

    </div>
  );
}
/* PROFILE */

function Profile() {
  return (
    <div className="page-grid">
      <div className="card wide-card profile-card">
        <div className="large-avatar">F</div>

        <h2>Farmer</h2>
        <p>farmer@example.com</p>

        <div className="profile-details">
          <div>
            <span>ROLE</span>
            <strong>Farmer</strong>
          </div>

          <div>
            <span>LOCATION</span>
            <strong>Andhra Pradesh</strong>
          </div>

          <div>
            <span>STATUS</span>
            <strong className="verified">Verified</strong>
          </div>
        </div>
      </div>
    </div>
  );
}

/* SMALL COMPONENTS */

function Stat({ title, value, text }) {
  return (
    <div className="card stat-card">
      <span className="card-label">{title}</span>
      <h3>{value}</h3>
      <p>{text}</p>
    </div>
  );
}

function Buyer({ name, location }) {
  return (
    <div className="buyer-row">
      <div className="buyer-icon">{name[0]}</div>

      <div className="buyer-info">
        <strong>{name}</strong>
        <span>{location}</span>
      </div>

      <span className="verified">Verified</span>
    </div>
  );
}
function Login({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
const handleLogin = async () => {
  try {
    const response = await fetch("http://127.0.0.1:8000/users/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });

    const data = await response.json();
    console.log("LOGIN RESPONSE:", data);

    if (!response.ok) {
      alert(data.detail || "Login failed");
      return;
    }

    localStorage.setItem("access_token", data.access_token);
    onLogin(data.role);
  } catch (error) {
    console.error(error);
    alert("Unable to connect to LinkHarvest backend");
  }
};

  return (
    <div className="login-page">

      {/* LEFT BRAND SECTION */}
      <div className="login-brand">

        <div className="brand-content">

          <div className="login-logo">
            LH
          </div>

          <h1>
            Link<span>Harvest</span>
          </h1>

          <p className="brand-tagline">
            Smart Agricultural Market Linkage
          </p>

          <div className="brand-line"></div>

          <p className="brand-description">
            Empowering farmers with market intelligence
            and connecting them with the right buyers.
          </p>

          <div className="brand-features">

            <div className="brand-feature">
              <div className="feature-icon">↗</div>
              <div>
                <strong>Market Intelligence</strong>
                <span>Real-time prices & trends</span>
              </div>
            </div>

            <div className="brand-feature">
              <div className="feature-icon">*</div>
              <div>
                <strong>Better Selling Decisions</strong>
                <span>AI-powered sell / hold advice</span>
              </div>
            </div>

            <div className="brand-feature">
              <div className="feature-icon">♧</div>
              <div>
                <strong>Connect With Buyers</strong>
                <span>Verified buyers & fair prices</span>
              </div>
            </div>

          </div>

        </div>

        <div className="brand-footer">
          LinkHarvest • Connecting farms to markets
        </div>

      </div>


      {/* RIGHT LOGIN SECTION */}
      <div className="login-area">

        <div className="login-card">

          {/* TABS */}
          <div className="login-tabs">

            <button
              className={mode === "login" ? "tab-active" : ""}
              onClick={() => setMode("login")}
            >
              Login
            </button>

            <button
              className={mode === "register" ? "tab-active" : ""}
              onClick={() => setMode("register")}
            >
              Register
            </button>

          </div>


          {/* HEADING */}
          <div className="login-heading">

            <span className="card-label">
              {mode === "login"
                ? "WELCOME BACK"
                : "JOIN LINKHARVEST"}
            </span>

            <h2>
              {mode === "login"
                ? "Welcome back"
                : "Create your account"}
            </h2>

            <p>
              {mode === "login"
                ? "Sign in to continue to LinkHarvest."
                : "Create an account and start connecting with the market."}
            </p>

          </div>


          {/* REGISTER NAME */}
          {mode === "register" && (
            <div className="form-group">
              <label>FULL NAME</label>

              <input
                type="text"
                placeholder="Enter your full name"
              />
            </div>
          )}


          {/* EMAIL */}
          <div className="form-group">
            <label>EMAIL</label>

            <input
               type="email"
               placeholder="you@example.com"
               value={email}
               onChange={(e) => setEmail(e.target.value)}
            />
          </div>


          {/* PASSWORD */}
          <div className="form-group">
            <label>PASSWORD</label>

            <input
               type="password"
               placeholder="Enter your password"
               value={password}
               onChange={(e) => setPassword(e.target.value)}
            />
          </div>


          {/* REGISTER ROLE */}
          {mode === "register" && (
            <div className="role-selection">

              <label>ACCOUNT TYPE</label>

              <div className="role-options">

                <button className="role-selected">
                  🌾 Farmer
                </button>

                <button>
                  🏢 Buyer
                </button>

              </div>

            </div>
          )}


          {/* LOGIN OPTIONS */}
          {mode === "login" && (
            <div className="login-options">

              <label>
                <input type="checkbox" />
                <span>Remember me</span>
              </label>

              <button className="forgot-btn">
                Forgot password?
              </button>

            </div>
          )}


          {/* MAIN BUTTON */}
          <button
            className="login-btn"
            onClick={mode === "login" ? handleLogin : onLogin}
          >
            {mode === "login"
              ? "Login to LinkHarvest →"
              : "Create Account →"}
          </button>


          {/* DIVIDER */}
          <div className="or-divider">
            <span></span>
            <p>or</p>
            <span></span>
          </div>
<div className="google-login-wrapper">
  <GoogleLogin
    onSuccess={async (credentialResponse) => {
      try {
        const response = await fetch(
          "http://127.0.0.1:8000/users/google",
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              credential: credentialResponse.credential,
            }),
          }
        );

        const data = await response.json();
    console.log("LOGIN RESPONSE:", data);

        if (!response.ok) {
          alert(data.detail || "Google login failed");
          return;
        }

        console.log("LinkHarvest Google login successful");
        console.log(data);

        // Save LinkHarvest JWT
        localStorage.setItem("access_token", data.access_token);

        // Login to the application
        onLogin(data.role);
      } catch (error) {
        console.error("Google login error:", error);
        alert("Unable to connect to LinkHarvest server");
      }
    }}
    onError={() => {
      console.log("Google login failed");
      alert("Google login failed");
    }}
    text="continue_with"
    shape="rectangular"
  />
</div>


          {/* FOOTER */}
          <p className="login-note">

            {mode === "login"
              ? "Demo mode — authentication will be connected to FastAPI."
              : "Demo mode — account verification will be connected to FastAPI."}

          </p>

        </div>

      </div>

    </div>
  );
}
export default App;













