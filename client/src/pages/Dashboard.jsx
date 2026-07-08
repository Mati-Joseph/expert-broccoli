// client/src/pages/Dashboard.jsx
import { useEffect, useState } from "react";
import api from "../api/axios";

function Dashboard() {
  const [user, setUser] = useState(null);
  const [users, setUsers] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    // fetch current user
    api
      .get("/auth/me")
      .then((res) => setUser(res.data))
      .catch(() => setError("Not logged in or token expired"));

    // fetch all users
    api
      .get("/users/")
      .then((res) => setUsers(res.data.users))
      .catch((err) => console.error(err));
  }, []);

  function handleLogout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    window.location.href = "/";
  }

  if (error) return <p style={{ color: "red" }}>{error}</p>;
  if (!user) return <p>Loading...</p>;

  return (
    <div>
      <h2>Dashboard</h2>
      <p>Welcome, {user.name}!</p>
      <p>Email: {user.email}</p>
      <button onClick={handleLogout}>Logout</button>

      <hr />
      <h3>All Users</h3>
      <ul>
        {users.map((u) => (
          <li key={u.id}>
            {u.name} — {u.email}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default Dashboard;
