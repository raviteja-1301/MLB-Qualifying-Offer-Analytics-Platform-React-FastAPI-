import { useEffect, useState } from "react";
import "./App.css";

const currencyFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

const API_ENDPOINT = "/api/qualifying-offer";

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [updatedAt, setUpdatedAt] = useState(null);

  const fetchData = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_ENDPOINT}?top_n=125&bin_count=10`, {
        cache: "no-store",
      });

      if (!response.ok) {
        let message = `Request failed ${response.status}`;
        try {
          const payload = await response.json();
          const detail = payload?.detail;
          message =
            typeof detail === "string"
              ? detail
              : detail?.detail || JSON.stringify(payload);
        } catch {
          // ignore
        }
        throw new Error(message);
      }

      const payload = await response.json();
      setData(payload);
      setUpdatedAt(payload?.fetched_at ? new Date(payload.fetched_at) : new Date());
    } catch (err) {
      setError(
        `Unable to fetch salary data (last error: ${err?.message || "unknown"}). Try again or check your network.`,
      );
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleRefresh = () => {
    fetchData();
  };

  return (
    <div className="app-shell">
      <header className="team-header">
        <div className="team-mark">
          <img src="/phillies-logo.svg" alt="Philadelphia Phillies logo" />
          <span>Philadelphia Phillies</span>
        </div>
      </header>

      <header className="hero">
        <div className="pill">Qualifying Offer Tracker</div>
        <h1>
          Calculate the next
          <span className="accent"> MLB qualifying offer</span>
        </h1>
        <p className="lede">
          The qualifying offer equals the average of the 125 highest MLB
          salaries. We fetch the latest salary sheet every time you load or
          refresh to give you an up-to-the-minute projection.
        </p>
        <div className="actions">
          <button
            className="btn primary"
            onClick={handleRefresh}
            disabled={loading}
          >
            {loading ? "Refreshing…" : "Refresh dataset"}
          </button>
        </div>
        {updatedAt && (
          <p className="muted">Last updated {updatedAt.toLocaleString()}</p>
        )}
        {error && <div className="banner error">⚠️ {error}</div>}
      </header>

      <main className="content-grid">
        <section className="card highlight">
          <p className="label">Projected qualifying offer</p>
          <p className="offer-value">
            {data?.qualifying_offer
              ? currencyFormatter.format(Math.round(data.qualifying_offer))
              : "—"}
          </p>
          <p className="muted">
            Averaged from the top {data?.offer_sample_size ?? "—"} salaries found
          </p>
        </section>

        <section className="card chart">
          <div className="section-heading">
            <div>
              <p className="label">Top salary snapshot</p>
              <h3>Top 10 earners</h3>
            </div>
          </div>
          <div className="bar-list">
            {data?.top_ten?.length ? (
              data.top_ten.map((player, index) => {
                const maxSalary = data.top_ten[0].salary || 1;
                const width = Math.round((player.salary / maxSalary) * 100);
                return (
                  <div className="bar-row" key={player.name + index}>
                    <div className="bar-label">
                      <span className="rank">#{index + 1}</span> {player.name}
                    </div>
                    <div className="bar-track">
                      <div
                        className="bar-fill"
                        style={{ width: `${width}%` }}
                      />
                    </div>
                    <div className="bar-value">
                      {currencyFormatter.format(player.salary)}
                    </div>
                  </div>
                );
              })
            ) : (
              <p className="muted">No salaries available yet.</p>
            )}
          </div>
        </section>

        <section className="card chart">
          <div className="section-heading">
            <div>
              <p className="label">Salary distribution</p>
              <h3>League-wide spread</h3>
            </div>
          </div>
          {data?.histogram?.bins?.length ? (
            <div className="histogram">
              {(() => {
                const bins = data.histogram.bins;
                const maxBin = Math.max(...bins.map((bin) => bin.count), 1);

                return bins.map((bin, idx) => {
                  const width = Math.round((bin.count / maxBin) * 100);
                  return (
                    <div className="hist-row" key={idx}>
                      <div className="hist-label">
                        {currencyFormatter.format(Math.round(bin.start))} –{" "}
                        {currencyFormatter.format(Math.round(bin.end))}
                      </div>
                      <div className="hist-track">
                        <div
                          className="hist-fill"
                          style={{ width: `${width}%` }}
                        />
                      </div>
                      <div className="hist-count">{bin.count}</div>
                    </div>
                  );
                });
              })()}
            </div>
          ) : (
            <p className="muted">No salaries available yet.</p>
          )}
        </section>
      </main>

      <footer className="footer">
        © {new Date().getFullYear()} Philadelphia Phillies Qualifying Offer
        Tracker
      </footer>
    </div>
  );
}

export default App;
