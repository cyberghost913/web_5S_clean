import { useState } from "react";
import { registerRequest } from "../api/auth";
import { useNavigate } from "react-router-dom";

export default function Register() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  const validateUsername = (username) => {
    // только латиница, цифры, ., _, -, длина 3-32
    return /^[a-zA-Z0-9._-]{3,32}$/.test(username);
  };

  const validatePassword = (password) => {
    // минимум 8 символов, хотя бы 1 заглавная, 1 строчная, 1 цифра, 1 спецсимвол
    return /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?]).{8,}$/.test(password);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateUsername(username)) {
      alert("Логин должен быть 3-32 символа: латиница, цифры, ., _, -");
      return;
    }

    if (!validatePassword(password)) {
      alert("Пароль должен быть минимум 8 символов, с заглавной, строчной, цифрой и спецсимволом");
      return;
    }

    setLoading(true);
    try {
      await registerRequest(username, password);
      alert("Вы успешно зарегистрировались, можете логиниться");
      navigate("/login");
    } catch (err) {
      console.error("Registration failed:", err);
      alert("Такой логин уже существует");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "10px", maxWidth: 420 }}>
      <h2>Регистрация</h2>
      <input placeholder="Логин" value={username} onChange={(e) => setUsername(e.target.value)} />
      <input placeholder="Пароль" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button type="submit" disabled={loading}>
        {loading ? "Выполняется..." : "Зарегистрироваться"}
      </button>
    </form>
  );
}
