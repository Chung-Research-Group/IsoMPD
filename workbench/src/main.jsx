import { Component } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import "./styles/base.css";
import "./styles/charts.css";
import "./styles/app.css";

// Show a message instead of an empty page if something fails.
class Boundary extends Component {
  constructor(props) {
    super(props);
    this.state = { error: null };
  }

  static getDerivedStateFromError(error) {
    return { error };
  }

  render() {
    if (!this.state.error) return this.props.children;
    return (
      <main className="content">
        <div className="error" id="crash" role="alert">
          <p>The app stopped: {String(this.state.error.message || this.state.error)}</p>
          <p>Reload the page to start again.</p>
          <button type="button" className="button" onClick={() => window.location.reload()}>Reload the page</button>
        </div>
      </main>
    );
  }
}

const root = document.getElementById("root");
let config = null;
try {
  config = JSON.parse(document.getElementById("isompd-config").textContent);
} catch (err) {
  root.textContent = "This file is the page template. Run `isompd app` to open the app.";
}
if (config)
  createRoot(root).render(
    <Boundary>
      <App config={config} />
    </Boundary>,
  );
