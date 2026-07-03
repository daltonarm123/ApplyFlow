import { StatusBar } from "expo-status-bar";
import { useState } from "react";
import {
  Pressable,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";

const API = process.env.EXPO_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export default function App() {
  const [name, setName] = useState("Dalton");
  const [email, setEmail] = useState("dalton@example.com");
  const [password, setPassword] = useState("change-me-123");
  const [roles, setRoles] = useState("software engineer, backend engineer");
  const [status, setStatus] = useState("Ready");
  const [matches, setMatches] = useState([]);
  const [token, setToken] = useState("");

  function authHeaders() {
    return {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    };
  }

  async function register() {
    const response = await fetch(`${API}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    });

    if (response.ok) {
      setStatus("Registered account");
    } else {
      setStatus("Account exists or registration failed");
    }
  }

  async function login() {
    const response = await fetch(`${API}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!response.ok) {
      setStatus("Login failed");
      return;
    }
    const data = await response.json();
    setToken(data.access_token);
    setStatus("Logged in");
  }

  async function savePrefs() {
    await fetch(`${API}/onboarding/preferences`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({
        desired_titles: roles.split(",").map((r) => r.trim()),
        keywords: roles.split(",").map((r) => r.trim()),
        locations: ["remote"],
        remote_types: ["remote", "hybrid"],
        employment_types: ["full_time", "internship"],
        minimum_salary: 70000,
        auto_apply_enabled: true,
        minimum_fit_score: 80,
        daily_application_limit: 20,
      }),
    });
    setStatus("Preferences saved");
  }

  async function score() {
    const response = await fetch(`${API}/jobs/matches`, { headers: authHeaders() });
    const data = await response.json();
    setMatches(data.slice(0, 10));
    setStatus(`Loaded ${data.length} matches`);
  }

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <ScrollView contentContainerStyle={styles.container}>
        <Text style={styles.title}>ApplyFlow Mobile</Text>
        <Text style={styles.subtitle}>Set job intent first, then launch automatic applications.</Text>

        <TextInput value={name} onChangeText={setName} style={styles.input} placeholder="Name" />
        <TextInput value={email} onChangeText={setEmail} style={styles.input} placeholder="Email" />
        <TextInput value={password} onChangeText={setPassword} style={styles.input} placeholder="Password" secureTextEntry />
        <TextInput value={roles} onChangeText={setRoles} style={styles.input} placeholder="Desired roles" />

        <Pressable style={styles.primary} onPress={register}>
          <Text style={styles.btnText}>Register</Text>
        </Pressable>
        <Pressable style={styles.secondary} onPress={login}>
          <Text style={styles.btnText}>Login</Text>
        </Pressable>
        <Pressable style={styles.primary} onPress={savePrefs}>
          <Text style={styles.btnText}>Save Preferences</Text>
        </Pressable>
        <Pressable style={styles.secondary} onPress={score}>
          <Text style={styles.btnText}>Score Matches</Text>
        </Pressable>

        <Text style={styles.status}>{status}</Text>

        <View style={styles.list}>
          {matches.map((item) => (
            <Text key={item.job_id} style={styles.item}>
              {item.title} - {item.final_score}%
            </Text>
          ))}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: {
    flex: 1,
    backgroundColor: "#fff8f0",
  },
  container: {
    padding: 20,
    gap: 12,
  },
  title: {
    fontSize: 30,
    fontWeight: "800",
    color: "#171717",
  },
  subtitle: {
    color: "#434343",
  },
  input: {
    borderWidth: 2,
    borderColor: "#171717",
    borderRadius: 12,
    padding: 12,
    backgroundColor: "#fff",
  },
  primary: {
    backgroundColor: "#ff5a1f",
    padding: 12,
    borderRadius: 12,
    alignItems: "center",
  },
  secondary: {
    backgroundColor: "#1a7f64",
    padding: 12,
    borderRadius: 12,
    alignItems: "center",
  },
  btnText: {
    color: "white",
    fontWeight: "700",
  },
  status: {
    fontWeight: "700",
  },
  list: {
    borderWidth: 2,
    borderColor: "#171717",
    borderRadius: 12,
    padding: 12,
    backgroundColor: "#ffffffcc",
    gap: 8,
  },
  item: {
    color: "#1d1d1d",
  },
});
