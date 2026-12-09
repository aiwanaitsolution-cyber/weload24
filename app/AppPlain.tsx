import React, { useEffect, useState } from "react";
import {
  Alert,
  BackHandler,
  Image,
  ImageSourcePropType,
  Modal,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import * as ImagePicker from "expo-image-picker";
import * as Location from "expo-location";
import { Bike, CarFront, Package, Truck } from "lucide-react-native";
import MapView, { Marker, Region } from "react-native-maps";
import { api, setAccessToken } from "./src/services/api";
const word = require("./assets/logo-wordmark.png"),
  scene = require("./assets/delivery-scene.png"),
  parcel = require("./assets/parcel-art.png");
type Role = "customer" | "rider";
type Screen =
  | "login"
  | "otp"
  | "customer"
  | "rider"
  | "locations"
  | "parcel"
  | "vehicle"
  | "review"
  | "tracking"
  | "orders"
  | "payments"
  | "tasks"
  | "earnings"
  | "profile"
  | "kyc"
  | "support"
  | "chat"
  | "call";
type Status = "none" | "pending" | "approved" | "rejected";
type OrderSummary = {
  id: string;
  status: string;
  vehicle_type: string;
  estimated_fare: string | number;
  payment_method: string;
  created_at: string;
  rider_id?: string | null;
};
type RiderTask = {
  offer_id: string;
  order_id: string;
  status: string;
  vehicle_type: string;
  estimated_fare: string | number;
  pickup: AddressDetails;
  drop_area?: string | null;
  receiver_name?: string | null;
  receiver_phone_masked?: string | null;
  category?: string | null;
  weight_kg?: string | number | null;
  expires_at: string;
  batch_number: number;
};
type TrackingState = { order_id: string; status: string; events: Array<{ status: string; created_at: string }>; rider?: { latitude?: number; longitude?: number; stale?: boolean } | null };
type RiderEarning = { id: string; order_id: string; gross_amount: string | number; commission_rate: string | number; net_amount: string | number; status: string; created_at: string };
type PaymentSummary = {
  payment_id: string;
  order_id: string;
  status: string;
  method: string;
  amount: string | number;
  created_at: string;
};
type AddressTarget = "pickup" | "drop";
type AddressDetails = {
  address: string;
  flat: string;
  landmark: string;
  contactName: string;
  contactPhone: string;
  latitude: number;
  longitude: number;
};
type Kyc = {
  name: string;
  email: string;
  phone: string;
  phoneOtp: string;
  emailOtp: string;
  phoneOk: boolean;
  emailOk: boolean;
  aadhar: string;
  pan: string;
  dl: string;
  contact1Name: string;
  contact1No: string;
  contact1Relation: string;
  contact2Name: string;
  contact2No: string;
  contact2Relation: string;
  docs: Record<string, string>;
};
const blank: Kyc = {
  name: "",
  email: "",
  phone: "",
  phoneOtp: "",
  emailOtp: "",
  phoneOk: false,
  emailOk: false,
  aadhar: "",
  pan: "",
  dl: "",
  contact1Name: "",
  contact1No: "",
  contact1Relation: "",
  contact2Name: "",
  contact2No: "",
  contact2Relation: "",
  docs: {},
};
// React Native exposes the absolute-fill style at runtime in the bundled version.
const S = StyleSheet.create({
  root: { flex: 1, backgroundColor: "#fff" },
  header: {
    height: 94,
    paddingHorizontal: 24,
    paddingTop: 24,
    paddingBottom: 12,
    borderBottomWidth: 1,
    borderBottomColor: "#e2e8f0",
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
  },
  logo: { width: 132, height: 48 },
  profile: { flexDirection: "row", alignItems: "center", gap: 9 },
  profileCopy: { alignItems: "flex-end" },
  profileName: { color: "#071b43", fontSize: 12, fontWeight: "800" },
  profileRole: { color: "#8496ae", fontSize: 10, marginTop: 2 },
  avatar: {
    width: 38,
    height: 38,
    borderRadius: 19,
    backgroundColor: "#071b43",
    alignItems: "center",
    justifyContent: "center",
  },
  avatarText: { color: "#fff", fontSize: 14, fontWeight: "800" },
  scroll: { padding: 20, paddingBottom: 140 },
  hero: {
    backgroundColor: "#eaf5ff",
    borderRadius: 20,
    overflow: "hidden",
    marginBottom: 20,
    borderWidth: 1,
    borderColor: "#d7e8f7",
  },
  heroImg: { width: "100%", height: 190 },
  loginHero: { marginBottom: 14 },
  loginHeroImg: { width: "100%", height: 112 },
  heroCopy: { padding: 22 },
  heroKicker: {
    color: "#c35b13",
    fontSize: 11,
    fontWeight: "800",
    letterSpacing: 1.5,
  },
  heroTitle: {
    fontSize: 31,
    lineHeight: 36,
    color: "#071b43",
    fontWeight: "800",
    marginTop: 9,
    marginBottom: 8,
  },
  serviceGrid: { flexDirection: "row", gap: 12, marginBottom: 20 },
  serviceCard: {
    flex: 1,
    borderWidth: 1,
    borderColor: "#e2e8ef",
    borderRadius: 14,
    padding: 15,
    backgroundColor: "#fff",
    minHeight: 106,
  },
  serviceIcon: { fontSize: 24, marginBottom: 9 },
  serviceTitle: { fontSize: 15, color: "#071b43", fontWeight: "800" },
  serviceSub: { fontSize: 12, color: "#6a7e97", marginTop: 6, lineHeight: 17 },
  vehicleList: { gap: 12, marginBottom: 18 },
  vehicleOption: { flexDirection: "row", alignItems: "center", gap: 14, borderWidth: 1, borderColor: "#dce5ef", borderRadius: 14, padding: 14, backgroundColor: "#fff" },
  vehicleOptionSelected: { borderColor: "#ff6b00", backgroundColor: "#fff7f0", borderWidth: 2 },
  vehicleIllustration: { width: 66, height: 66, borderRadius: 14, alignItems: "center", justifyContent: "center", backgroundColor: "#eaf5ff" },
  vehicleInfo: { flex: 1 },
  vehicleName: { fontSize: 16, color: "#071b43", fontWeight: "800" },
  vehicleMeta: { fontSize: 12, color: "#647a94", marginTop: 5 },
  statsRow: { flexDirection: "row", gap: 10, marginBottom: 20 },
  stat: {
    flex: 1,
    borderRadius: 13,
    padding: 15,
    backgroundColor: "#fff1e4",
    borderWidth: 1,
    borderColor: "#ffe1c8",
  },
  statBlue: { backgroundColor: "#123c67", borderColor: "#123c67" },
  statGreen: { backgroundColor: "#eaf7ef", borderColor: "#d7ebdf" },
  statLabel: { fontSize: 9, fontWeight: "800", color: "#5a728e" },
  statValue: {
    fontSize: 23,
    fontWeight: "800",
    color: "#071b43",
    marginTop: 8,
  },
  statValueLight: { color: "#fff" },
  statHint: { fontSize: 9, color: "#70869f", marginTop: 6 },
  welcome: {
    backgroundColor: "#103b66",
    borderRadius: 18,
    padding: 22,
    marginBottom: 18,
  },
  welcomeKicker: {
    fontSize: 10,
    color: "#a9c8e6",
    letterSpacing: 1.4,
    fontWeight: "800",
  },
  welcomeTitle: {
    fontSize: 27,
    lineHeight: 33,
    color: "#fff",
    fontWeight: "800",
    marginTop: 10,
  },
  welcomeSub: { fontSize: 12, color: "#c4d7ea", marginTop: 8 },
  tag: { color: "#c94d0a", fontWeight: "800", fontSize: 12, marginBottom: 10 },
  h1: {
    fontSize: 34,
    lineHeight: 41,
    color: "#071b43",
    fontWeight: "800",
    marginBottom: 10,
  },
  h2: { fontSize: 22, color: "#071b43", fontWeight: "800", marginBottom: 12 },
  sub: { fontSize: 15, lineHeight: 23, color: "#51627b", marginBottom: 18 },
  card: {
    borderWidth: 1,
    borderColor: "#dce5ef",
    borderRadius: 18,
    padding: 20,
    marginBottom: 18,
    backgroundColor: "#fff",
  },
  inputWrap: { marginBottom: 14 },
  label: { fontSize: 13, color: "#071b43", fontWeight: "800", marginBottom: 7 },
  input: {
    borderWidth: 1,
    borderColor: "#dce5ef",
    borderRadius: 9,
    padding: 13,
    color: "#071b43",
    fontSize: 15,
  },
  button: {
    backgroundColor: "#ff6b00",
    borderRadius: 12,
    padding: 16,
    marginTop: 12,
    flexDirection: "row",
    justifyContent: "space-between",
  },
  secondary: {
    backgroundColor: "#eff8ff",
    borderWidth: 1,
    borderColor: "#cfe0f1",
  },
  buttonText: { color: "#071b43", fontWeight: "800", fontSize: 16 },
  muted: { color: "#8496ae", fontSize: 13, lineHeight: 20 },
  error: { color: "#c62828", fontSize: 13, marginBottom: 12 },
  chipRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    marginVertical: 12,
  },
  chip: {
    borderWidth: 1,
    borderColor: "#dce5ef",
    borderRadius: 9,
    padding: 12,
  },
  chipOn: { borderColor: "#ff6b00", backgroundColor: "#fff4ea" },
  chipText: { color: "#071b43", fontSize: 12, fontWeight: "700" },
  green: { color: "#1f8b4c", fontWeight: "800" },
  red: { color: "#c62828", fontWeight: "800" },
  nav: {
    position: "absolute",
    left: 16,
    right: 16,
    bottom: 46,
    borderWidth: 1.5,
    borderColor: "#dce5ef",
    borderRadius: 18,
    paddingVertical: 16,
    paddingHorizontal: 10,
    flexDirection: "row",
    justifyContent: "space-around",
    backgroundColor: "#fff",
    elevation: 8,
    shadowColor: "#071b43",
    shadowOpacity: 0.1,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 4 },
  },
  navText: { fontSize: 13, color: "#071b43", fontWeight: "800" },
  row: { flexDirection: "row", alignItems: "center", gap: 10 },
  flex: { flex: 1 },
  overlay: {
    ...StyleSheet.absoluteFill,
    backgroundColor: "rgba(7,27,67,.22)",
    justifyContent: "flex-start",
    alignItems: "flex-end",
    paddingTop: 104,
    paddingHorizontal: 18,
    zIndex: 10,
  },
  accountSheet: {
    width: 260,
    borderRadius: 18,
    padding: 18,
    backgroundColor: "#fff",
    borderWidth: 1,
    borderColor: "#dce5ef",
    elevation: 12,
    shadowColor: "#071b43",
    shadowOpacity: 0.18,
    shadowRadius: 18,
    shadowOffset: { width: 0, height: 8 },
  },
  accountTitle: {
    fontSize: 17,
    color: "#071b43",
    fontWeight: "800",
    marginBottom: 4,
  },
  accountLine: { fontSize: 13, color: "#51627b", marginBottom: 8 },
  profileHero: {
    flexDirection: "row",
    alignItems: "center",
    gap: 16,
    padding: 18,
    backgroundColor: "#eef7ff",
    borderColor: "#d7e8f7",
  },
  profileAvatarLarge: {
    width: 82,
    height: 82,
    borderRadius: 41,
    backgroundColor: "#123c67",
    alignItems: "center",
    justifyContent: "center",
    overflow: "hidden",
  },
  profileAvatarImage: { width: "100%", height: "100%" },
  profileAvatarText: { color: "#fff", fontSize: 28, fontWeight: "800" },
  avatarButton: {
    marginTop: 8,
    paddingVertical: 7,
    paddingHorizontal: 10,
    borderRadius: 8,
    backgroundColor: "#fff",
    borderWidth: 1,
    borderColor: "#cfe0f1",
  },
  avatarButtonText: { color: "#c94d0a", fontSize: 11, fontWeight: "800" },
  profileMeta: { flex: 1 },
  profileMetaName: { color: "#071b43", fontSize: 20, fontWeight: "800" },
  profileMetaRole: { color: "#607895", fontSize: 12, marginTop: 4 },
  detailRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingVertical: 13,
    borderBottomWidth: 1,
    borderBottomColor: "#edf1f6",
  },
  detailLabel: { color: "#7b8da4", fontSize: 11, fontWeight: "700" },
  detailValue: { color: "#173352", fontSize: 13, fontWeight: "700", maxWidth: "65%", textAlign: "right" },
  closeText: {
    color: "#c94d0a",
    fontWeight: "800",
    fontSize: 13,
    marginTop: 10,
  },
  addressHeader: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 8 },
  addressTitle: { color: "#071b43", fontSize: 17, fontWeight: "800" },
  addressHint: { color: "#6a7e97", fontSize: 12, lineHeight: 18, marginBottom: 12 },
  mapButton: { borderRadius: 10, paddingVertical: 10, paddingHorizontal: 12, backgroundColor: "#eaf5ff", borderWidth: 1, borderColor: "#cfe0f1" },
  mapButtonText: { color: "#123c67", fontSize: 12, fontWeight: "800" },
  addressCard: { borderWidth: 1, borderColor: "#dce5ef", borderRadius: 15, padding: 15, marginBottom: 14, backgroundColor: "#fbfdff" },
  addressPreview: { color: "#173352", fontSize: 14, lineHeight: 20, marginBottom: 10 },
  addressBadge: { color: "#1f8b4c", fontSize: 11, fontWeight: "800", marginTop: 4 },
  modalBackdrop: { flex: 1, backgroundColor: "rgba(7,27,67,.35)", justifyContent: "flex-end" },
  mapSheet: { height: "88%", backgroundColor: "#fff", borderTopLeftRadius: 24, borderTopRightRadius: 24, padding: 16 },
  map: { flex: 1, minHeight: 300, borderRadius: 18, overflow: "hidden", marginVertical: 12 },
  mapTopRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  mapTitle: { color: "#071b43", fontSize: 20, fontWeight: "800" },
  mapClose: { color: "#c94d0a", fontWeight: "800", padding: 8 },
});
function Btn({
  label,
  onPress,
  secondary = false,
  disabled = false,
}: {
  label: string;
  onPress: () => void;
  secondary?: boolean;
  disabled?: boolean;
}) {
  return (
    <Pressable
      disabled={disabled}
      onPress={onPress}
      style={[
        S.button,
        secondary && S.secondary,
        disabled && { opacity: 0.45 },
      ]}
    >
      <Text style={S.buttonText}>{label}</Text>
      <Text style={S.buttonText}>→</Text>
    </Pressable>
  );
}
function Field({
  label,
  value,
  onChange,
  placeholder = "",
  numeric = false,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
  numeric?: boolean;
}) {
  return (
    <View style={S.inputWrap}>
      <Text style={S.label}>{label}</Text>
      <TextInput
        value={value}
        onChangeText={onChange}
        placeholder={placeholder}
        placeholderTextColor="#9aabc0"
        keyboardType={numeric ? "number-pad" : "default"}
        style={S.input}
      />
    </View>
  );
}
function Chips({
  values,
  value,
  onChange,
}: {
  values: string[];
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <View style={S.chipRow}>
      {values.map((v) => (
        <Pressable
          key={v}
          onPress={() => onChange(v)}
          style={[S.chip, v === value && S.chipOn]}
        >
          <Text style={S.chipText}>{v}</Text>
        </Pressable>
      ))}
    </View>
  );
}
function Card({ children }: { children: React.ReactNode }) {
  return <View style={S.card}>{children}</View>;
}
function AddressMapPicker({
  visible,
  title,
  initialRegion,
  onClose,
  onSelect,
}: {
  visible: boolean;
  title: string;
  initialRegion: Region;
  onClose: () => void;
  onSelect: (latitude: number, longitude: number) => void;
}) {
  const [region, setRegion] = useState<Region>(initialRegion);
  useEffect(() => {
    if (visible) setRegion(initialRegion);
  }, [visible, initialRegion.latitude, initialRegion.longitude]);
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <View style={S.modalBackdrop}>
        <View style={S.mapSheet}>
          <View style={S.mapTopRow}>
            <Text style={S.mapTitle}>{title}</Text>
            <Pressable onPress={onClose}><Text style={S.mapClose}>Close</Text></Pressable>
          </View>
          <Text style={S.addressHint}>Move the map and place the pin exactly at the gate or entrance.</Text>
          <MapView
            style={S.map}
            initialRegion={initialRegion}
            region={region}
            onRegionChangeComplete={setRegion}
            showsUserLocation
            showsMyLocationButton
          >
            <Marker coordinate={{ latitude: region.latitude, longitude: region.longitude }} />
          </MapView>
          <Btn label="Use this location" onPress={() => onSelect(region.latitude, region.longitude)} />
        </View>
      </View>
    </Modal>
  );
}
export default function AppPlain() {
  const [screen, setScreen] = useState<Screen>("login"),
    [role, setRole] = useState<Role>("customer"),
    [signed, setSigned] = useState(false),
    [phone, setPhone] = useState(""),
    [otp, setOtp] = useState(""),
    [otpRequestId, setOtpRequestId] = useState(""),
    [demoOtp, setDemoOtp] = useState("123456"),
    [loading, setLoading] = useState(false),
    [error, setError] = useState(""),
    [status, setStatus] = useState<Status>("none"),
    [kyc, setKyc] = useState<Kyc>(blank),
    [chat, setChat] = useState(""),
    [messages, setMessages] = useState<string[]>([]),
    [accountOpen, setAccountOpen] = useState(false),
    [profileName, setProfileName] = useState(""),
    [profileEmail, setProfileEmail] = useState(""),
    [profileAvatar, setProfileAvatar] = useState<string | null>(null),
    [profileSaving, setProfileSaving] = useState(false),
    [pickup, setPickup] = useState("Sector 62, Noida"),
    [drop, setDrop] = useState("Sector 18, Noida"),
    [pickupFlat, setPickupFlat] = useState(""),
    [pickupLandmark, setPickupLandmark] = useState(""),
    [pickupContactName, setPickupContactName] = useState(""),
    [pickupContactPhone, setPickupContactPhone] = useState(""),
    [dropFlat, setDropFlat] = useState(""),
    [dropLandmark, setDropLandmark] = useState(""),
    [dropContactName, setDropContactName] = useState(""),
    [dropContactPhone, setDropContactPhone] = useState(""),
    [pickupCoordinates, setPickupCoordinates] = useState({ latitude: 28.6271, longitude: 77.3725 }),
    [dropCoordinates, setDropCoordinates] = useState({ latitude: 28.5687, longitude: 77.3219 }),
    [addressPicker, setAddressPicker] = useState<AddressTarget | null>(null),
    [addressBusy, setAddressBusy] = useState(false),
    [category, setCategory] = useState("Documents"),
    [weight, setWeight] = useState(""),
    [vehicle, setVehicle] = useState("2-wheeler"),
    [schedule, setSchedule] = useState("Now"),
      // COD keeps the local demo booking journey runnable without Razorpay keys.
      [paymentMethod, setPaymentMethod] = useState("Cash"),
      [currentOrderId, setCurrentOrderId] = useState(""),
    [orders, setOrders] = useState<OrderSummary[]>([]),
    [ordersLoading, setOrdersLoading] = useState(false),
    [payments, setPayments] = useState<PaymentSummary[]>([]),
    [paymentsLoading, setPaymentsLoading] = useState(false),
    [stage, setStage] = useState(0),
    [riderOnline, setRiderOnline] = useState(false),
    [riderTasks, setRiderTasks] = useState<RiderTask[]>([]),
    [riderActiveOrders, setRiderActiveOrders] = useState<OrderSummary[]>([]),
    [riderEarnings, setRiderEarnings] = useState<RiderEarning[]>([]),
    [riderBusy, setRiderBusy] = useState(false),
    [trackingState, setTrackingState] = useState<TrackingState | null>(null),
    [trackingStale, setTrackingStale] = useState(false);
  const set = (k: keyof Kyc, v: any) => setKyc((x) => ({ ...x, [k]: v }));
  const go = (s: Screen) => {
    setError("");
    setScreen(s);
  };
  const fail = (s: string) => setError(s);
  const addressDetails = (target: AddressTarget): AddressDetails => target === "pickup"
    ? { address: pickup, flat: pickupFlat, landmark: pickupLandmark, contactName: pickupContactName, contactPhone: pickupContactPhone, ...pickupCoordinates }
    : { address: drop, flat: dropFlat, landmark: dropLandmark, contactName: dropContactName, contactPhone: dropContactPhone, ...dropCoordinates };
  const setAddressCoordinates = (target: AddressTarget, latitude: number, longitude: number, formatted?: string) => {
    if (target === "pickup") {
      setPickupCoordinates({ latitude, longitude });
      if (formatted) setPickup(formatted);
    } else {
      setDropCoordinates({ latitude, longitude });
      if (formatted) setDrop(formatted);
    }
  };
  async function useDeviceLocation(target: AddressTarget) {
    setAddressBusy(true);
    try {
      const permission = await Location.requestForegroundPermissionsAsync();
      if (!permission.granted) return fail("Allow location access to use your current position.");
      const position = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced });
      const { latitude, longitude } = position.coords;
      let formatted = "Pinned location";
      const places = await Location.reverseGeocodeAsync({ latitude, longitude });
      const place = places[0];
      if (place) formatted = [place.name, place.street, place.subregion || place.city, place.region].filter(Boolean).join(", ");
      setAddressCoordinates(target, latitude, longitude, formatted);
    } catch (e: any) {
      fail(e?.message || "Could not read your current location.");
    } finally {
      setAddressBusy(false);
    }
  }
  async function geocodeAddress(target: AddressTarget) {
    const details = addressDetails(target);
    const query = [details.flat, details.address, details.landmark, "Noida, Uttar Pradesh"].filter(Boolean).join(", ");
    if (!query.trim()) return fail("Enter an address first.");
    setAddressBusy(true);
    try {
      const result = await api<{ formatted_address: string; latitude: number; longitude: number }>("/geo/geocode", { method: "POST", body: JSON.stringify({ address: query }) });
      setAddressCoordinates(target, result.latitude, result.longitude, result.formatted_address);
      setAddressPicker(target);
    } catch (e: any) {
      fail(e?.message || "Address could not be found on the map.");
    } finally {
      setAddressBusy(false);
    }
  }
  async function refreshRiderTasks() {
    if (!signed || role !== "rider" || status !== "approved") return;
    try {
      const tasks = await api<RiderTask[]>("/rider/tasks");
      setRiderTasks(tasks);
      const active = await api<OrderSummary[]>("/rider/active-orders");
      setRiderActiveOrders(active);
    } catch (e: any) {
      if (screen === "tasks") fail(e?.message || "Could not load delivery requests.");
    }
  }
  async function toggleRiderOnline(next: boolean) {
    if (riderBusy) return;
    setRiderBusy(true);
    try {
      if (next) {
        const permission = await Location.requestForegroundPermissionsAsync();
        if (!permission.granted) throw new Error("Location permission is required to go online.");
        const position = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced });
        await api("/rider/location", { method: "POST", body: JSON.stringify({ latitude: position.coords.latitude, longitude: position.coords.longitude, captured_at: new Date(position.timestamp).toISOString(), client_sequence: Math.floor(position.timestamp) }) });
      }
      const result = await api<{ online: boolean; eligible: boolean; reason?: string }>("/rider/availability", { method: "POST", body: JSON.stringify({ online: next }) });
      if (!result.eligible && next) throw new Error(result.reason === "fresh_location_required" ? "Send a fresh location before going online." : "Rider is not eligible to go online.");
      setRiderOnline(result.online);
      if (result.online) await refreshRiderTasks();
    } catch (e: any) {
      fail(e?.message || "Could not change rider availability.");
    } finally {
      setRiderBusy(false);
    }
  }
  async function acceptRiderTask(task: RiderTask) {
    setRiderBusy(true);
    try {
      await api(`/rider/offers/${task.offer_id}/accept`, { method: "POST", body: JSON.stringify({ idempotency_key: `accept-${task.offer_id}-${Date.now()}` }) });
      setRiderTasks([]);
      Alert.alert("Delivery accepted", "The customer has been notified.");
    } catch (e: any) {
      fail(e?.message || "This delivery is no longer available.");
      await refreshRiderTasks();
    } finally {
      setRiderBusy(false);
    }
  }
  async function riderTransition(orderId: string, endpoint: string, otp?: string) {
    setRiderBusy(true);
    try {
      await api(`/orders/${orderId}/${endpoint}`, { method: "POST", body: JSON.stringify({ idempotency_key: `${endpoint}-${orderId}-${Date.now()}`, ...(otp ? { otp } : {}) }) });
      await refreshRiderTasks();
    } catch (e: any) {
      fail(e?.message || "Could not update delivery status.");
    } finally {
      setRiderBusy(false);
    }
  }
  async function refreshTracking() {
    if (!signed || !currentOrderId) return;
    try {
      const state = await api<TrackingState>(`/orders/${currentOrderId}/tracking`);
      setTrackingState(state);
      setTrackingStale(Boolean(state.rider?.stale));
      const map: Record<string, number> = { searching_rider: 0, rider_assigned: 1, rider_arriving: 1, pickup_verified: 2, in_transit: 3, delivery_attempted: 3, delivered: 4 };
      setStage(map[state.status] ?? 0);
    } catch (e: any) {
      if (screen === "tracking") fail(e?.message || "Could not refresh delivery status.");
    }
  }
  const addressPreview = (target: AddressTarget) => {
    const details = addressDetails(target);
    return [details.flat, details.address, details.landmark].filter(Boolean).join(", ") || "Add address details";
  };
  async function upload(k: string) {
    const r = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ["images"],
      quality: 0.75,
    });
    if (!r.canceled && r.assets[0]) {
      const asset = r.assets[0];
      const typeMap: Record<string, string> = { aadharFront: "aadhaar_front", aadharBack: "aadhaar_back", panFront: "pan_front", panBack: "pan_back", dlPhoto: "driving_license" };
      try {
        const mimeType = asset.mimeType === "image/png" ? "image/png" : "image/jpeg";
        const presign = await api<{ object_key: string; upload_url: string }>("/rider/kyc/documents/presign", { method: "POST", body: JSON.stringify({ document_type: typeMap[k], mime_type: mimeType }) });
        const blob = await (await fetch(asset.uri)).blob();
        const uploaded = await fetch(presign.upload_url, { method: "PUT", headers: { "Content-Type": mimeType }, body: blob });
        if (!uploaded.ok) throw new Error("Document upload failed");
        await api("/rider/kyc/documents/complete", { method: "POST", body: JSON.stringify({ document_type: typeMap[k], object_key: presign.object_key, mime_type: mimeType }) });
        set("docs", { ...kyc.docs, [k]: asset.uri });
      } catch (e: any) {
        fail(e?.message || "Could not upload document.");
      }
    }
  }
  async function chooseProfileAvatar() {
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) {
      fail("Allow gallery access to choose a profile photo.");
      return;
    }
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ["images"],
      allowsEditing: true,
      aspect: [1, 1],
      quality: 0.85,
    });
    if (!result.canceled && result.assets[0]?.uri) setProfileAvatar(result.assets[0].uri);
  }
  useEffect(() => {
    const subscription = BackHandler.addEventListener("hardwareBackPress", () => {
      if (screen === "otp") {
        go("login");
        setOtp("");
        return true;
      }
      if (signed && screen !== "customer" && screen !== "rider") {
        go(role === "rider" ? (status === "approved" ? "rider" : "kyc") : "customer");
        return true;
      }
      return false;
    });
    return () => subscription.remove();
  }, [screen, signed, role, status]);
  useEffect(() => {
    if (!signed || screen !== "orders") return;
    setOrdersLoading(true);
    api<OrderSummary[]>("/orders")
      .then(setOrders)
      .catch((e: any) => fail(e?.message || "Could not load your orders."))
      .finally(() => setOrdersLoading(false));
  }, [screen, signed]);
  useEffect(() => {
    if (!signed || screen !== "payments") return;
    setPaymentsLoading(true);
    api<PaymentSummary[]>("/payments")
      .then(setPayments)
      .catch((e: any) => fail(e?.message || "Could not load your payments."))
      .finally(() => setPaymentsLoading(false));
  }, [screen, signed]);
  useEffect(() => {
    if (!signed || role !== "rider" || status !== "approved" || !riderOnline) return;
    let cancelled = false;
    let subscription: Location.LocationSubscription | null = null;
    (async () => {
      const permission = await Location.requestForegroundPermissionsAsync();
      if (cancelled) return;
      if (!permission.granted) {
        setRiderOnline(false);
        fail("Location permission is required while you are online.");
        return;
      }
      subscription = await Location.watchPositionAsync({ accuracy: Location.Accuracy.Balanced, timeInterval: 15000, distanceInterval: 25 }, async (position) => {
        try {
          await api("/rider/location", { method: "POST", body: JSON.stringify({ latitude: position.coords.latitude, longitude: position.coords.longitude, captured_at: new Date(position.timestamp).toISOString(), client_sequence: Math.floor(position.timestamp) }) });
        } catch (e: any) {
          if (!cancelled) fail(e?.message || "Location update failed. Check your connection.");
        }
      });
    })().catch((e: any) => fail(e?.message || "Could not start location sharing."));
    return () => { cancelled = true; subscription?.remove(); };
  }, [signed, role, status, riderOnline]);
  useEffect(() => {
    if (!signed || role !== "rider") return;
    api<{ status: string }>("/rider/kyc/status").then((result) => {
      const mapped: Status = result.status === "approved" ? "approved" : result.status === "rejected" ? "rejected" : result.status === "submitted" || result.status === "under_review" || result.status === "correction_required" ? "pending" : "none";
      setStatus(mapped);
    }).catch(() => undefined);
  }, [signed, role]);
  useEffect(() => {
    if (!signed || role !== "rider" || status !== "approved") return;
    refreshRiderTasks();
    const timer = setInterval(refreshRiderTasks, 8000);
    return () => clearInterval(timer);
  }, [signed, role, status, screen]);
  useEffect(() => {
    if (!signed || role !== "rider" || screen !== "earnings") return;
    api<RiderEarning[]>("/rider/earnings").then(setRiderEarnings).catch((e: any) => fail(e?.message || "Could not load earnings."));
  }, [signed, role, screen]);
  useEffect(() => {
    if (!signed || screen !== "tracking" || !currentOrderId) return;
    refreshTracking();
    const timer = setInterval(refreshTracking, 5000);
    return () => clearInterval(timer);
  }, [signed, screen, currentOrderId]);
  const support = (
    <Card>
      <Text style={S.h2}>Need help?</Text>
      <Text style={S.sub}>
        Customer aur rider dono ke liye support available hai.
      </Text>
      <View style={S.row}>
        <View style={S.flex}>
          <Btn label="Chat" onPress={() => go("chat")} secondary />
        </View>
        <View style={S.flex}>
          <Btn label="Call" onPress={() => go("call")} secondary />
        </View>
      </View>
    </Card>
  );
  const accountName =
    profileName || (role === "rider" ? kyc.name || "Rider Partner" : "Customer");
  const initials = accountName
    .split(" ")
    .map((x) => x[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
  const header = (
    <View style={S.header}>
      <Image source={word} style={S.logo} resizeMode="contain" />
      {signed && (
        <Pressable
          accessibilityLabel="Open account"
          onPress={() => setAccountOpen(true)}
          style={S.profile}
        >
          <View style={S.profileCopy}>
            <Text style={S.profileName}>{accountName}</Text>
            <Text style={S.profileRole}>
              {role === "rider" ? "Rider partner" : "Customer"}
            </Text>
          </View>
          <View style={S.avatar}>
            <Text style={S.avatarText}>{initials}</Text>
          </View>
        </Pressable>
      )}
    </View>
  );
  const title = (tag: string, h: string, sub = "") => (
    <>
      <Text style={S.tag}>{tag}</Text>
      <Text style={S.h1}>{h}</Text>
      {sub && <Text style={S.sub}>{sub}</Text>}
    </>
  );
  let content: React.ReactNode;
  if (screen === "login")
    content = (
      <>
        <View style={[S.hero, S.loginHero]}>
          <Image source={scene} style={S.loginHeroImg} resizeMode="contain" />
        </View>
        {title(
          "WELCOME TO WELOAD24",
          "Deliveries,\nmade simple.",
          "Secure login with a one-time verification code.",
        )}
        {error && <Text style={S.error}>{error}</Text>}
        <Card>
          <Text style={S.h2}>Sign in as</Text>
          <Chips
            values={["Customer", "Rider"]}
            value={role === "customer" ? "Customer" : "Rider"}
            onChange={(v) => setRole(v.toLowerCase() as Role)}
          />
          <Field
            label="Mobile number"
            value={phone}
            onChange={setPhone}
            placeholder="10-digit mobile number"
            numeric
          />
          <Btn
            label={loading ? "Sending code…" : "Send verification code"}
            onPress={async () => {
              if (!/^\d{10}$/.test(phone)) return fail("Enter a valid 10-digit mobile number.");
              setLoading(true);
              try {
                const result = await api<{ request_id: string; demo_otp?: string }>("/auth/send-otp", { method: "POST", body: JSON.stringify({ phone, role }) });
                setOtpRequestId(result.request_id);
                if (result.demo_otp) setDemoOtp(result.demo_otp);
                go("otp");
              } catch (e: any) {
                fail(e?.message || "Could not send verification code.");
              } finally {
                setLoading(false);
              }
            }}
          />
        </Card>
      </>
    );
  else if (screen === "otp")
    content = (
      <>
        {title(
          "VERIFY NUMBER",
          "A quick hello.",
          `Demo mode · use OTP ${demoOtp}`,
        )}
        {error && <Text style={S.error}>{error}</Text>}
        <Card>
          <Field label="OTP" value={otp} onChange={setOtp} numeric />
          <Btn
            label={loading ? "Verifying…" : "Verify & continue"}
            onPress={async () => {
              if (!otpRequestId || otp.length < 4) return fail("Enter the verification code.");
              setLoading(true);
              try {
                const result = await api<{ access_token: string; user?: { name?: string | null; email?: string | null; phone?: string } }>("/auth/verify-otp", { method: "POST", body: JSON.stringify({ phone, role, otp, request_id: otpRequestId }) });
                setAccessToken(result.access_token);
                set("phone", phone);
                set("phoneOk", true);
                setProfileName(result.user?.name || (role === "rider" ? "" : "Customer"));
                setProfileEmail(result.user?.email || "");
                if (result.user?.phone) setPhone(result.user.phone.replace(/^\+91/, ""));
                setSigned(true);
                go(role === "rider" ? (status === "approved" ? "rider" : "kyc") : "customer");
              } catch (e: any) {
                const message = e?.message || "Verification failed.";
                if (role === "rider" && message.toLowerCase().includes("another role")) {
                  fail("This mobile number is already registered as a customer. Use a different 10-digit number for rider onboarding.");
                } else {
                  fail(message);
                }
              } finally {
                setLoading(false);
              }
            }}
          />
          <Btn
            label="Resend code"
            secondary
            onPress={() => go("login")}
          />
        </Card>
      </>
    );
  else if (screen === "customer")
    content = (
      <>
        <Text style={S.muted}>Noida, Uttar Pradesh · Same-city delivery</Text>
        <View style={S.hero}>
          <Image source={scene} style={S.heroImg} resizeMode="contain" />
          <View style={S.heroCopy}>
            <Text style={S.heroKicker}>MOVE SOMETHING GOOD</Text>
            <Text style={S.heroTitle}>
              A parcel today.{"\n"}A smile, delivered.
            </Text>
            <Text style={S.sub}>
              Big or small, we’ll get it there. Your city. Your delivery
              partner.
            </Text>
            <Btn
              label="Book a delivery"
              onPress={() => go("locations")}
            />
          </View>
        </View>
        <View style={S.serviceGrid}>
          <Pressable
            style={S.serviceCard}
            onPress={() => { setSchedule("Now"); go("locations"); }}
          >
            <Text style={S.serviceIcon}>📦</Text>
            <Text style={S.serviceTitle}>Send within city</Text>
            <Text style={S.serviceSub}>Doorstep to doorstep. Simple.</Text>
          </Pressable>
          <Pressable
            style={S.serviceCard}
            onPress={() => { setSchedule("Schedule later"); go("locations"); }}
          >
            <Text style={S.serviceIcon}>🕒</Text>
            <Text style={S.serviceTitle}>Plan a delivery</Text>
            <Text style={S.serviceSub}>Your parcel. On your schedule.</Text>
          </Pressable>
        </View>
        <Card>
          <Text style={S.h2}>Where are we headed?</Text>
          <Text style={S.sub}>
            Add pickup and drop locations to start a delivery.
          </Text>
          <Pressable
            style={[S.button, S.secondary]}
            onPress={() => go("locations")}
          >
            <Text style={S.buttonText}>Pickup location</Text>
            <Text style={S.buttonText}>＋</Text>
          </Pressable>
          <Pressable
            style={[S.button, S.secondary]}
            onPress={() => go("locations")}
          >
            <Text style={S.buttonText}>Drop location</Text>
            <Text style={S.buttonText}>＋</Text>
          </Pressable>
        </Card>
        <Text style={S.h2}>A ride for every load</Text>
        <View style={S.serviceGrid}>
          <Pressable style={S.serviceCard} onPress={() => { setVehicle("2-wheeler"); go("vehicle"); }}><View style={S.vehicleIllustration}><Bike size={34} color="#f06b14" /></View><Text style={S.serviceTitle}>2-wheeler</Text><Text style={S.serviceSub}>Small & speedy · Up to 20 kg</Text></Pressable>
          <Pressable style={S.serviceCard} onPress={() => { setVehicle("3-wheeler"); go("vehicle"); }}><View style={S.vehicleIllustration}><Truck size={34} color="#21649a" /></View><Text style={S.serviceTitle}>3-wheeler</Text><Text style={S.serviceSub}>More room · Up to 500 kg</Text></Pressable>
        </View>
        <View style={S.serviceGrid}>
          <Pressable style={S.serviceCard} onPress={() => { setVehicle("Pickup"); go("vehicle"); }}><View style={S.vehicleIllustration}><CarFront size={34} color="#3d8063" /></View><Text style={S.serviceTitle}>Pickup</Text><Text style={S.serviceSub}>Flexible load · Up to 700 kg</Text></Pressable>
          <Pressable style={S.serviceCard} onPress={() => { setVehicle("Truck"); go("vehicle"); }}><View style={S.vehicleIllustration}><Truck size={34} color="#9b5b28" /></View><Text style={S.serviceTitle}>Truck</Text><Text style={S.serviceSub}>Heavy loads · Up to 1,500 kg</Text></Pressable>
        </View>
        {support}
      </>
    );
  else if (screen === "rider")
    content = (
      <>
        <View style={S.welcome}>
          <Text style={S.welcomeKicker}>YOUR CITY. YOUR OPPORTUNITY.</Text>
          <Text style={S.welcomeTitle}>
            Hi {kyc.name?.split(" ")[0] || "Rider"}.{"\n"}Ready for your next
            mile?
          </Text>
          <Text style={S.welcomeSub}>
            {status === "approved"
              ? "Your time. Your ride. Your earnings."
              : "Let’s get you on the road."}
          </Text>
        </View>
        <View style={S.statsRow}>
          <View style={[S.stat, S.statBlue]}>
            <Text style={[S.statLabel, { color: "#b7d2ea" }]}>
              TODAY’S EARNINGS
            </Text>
            <Text style={[S.statValue, S.statValueLight]}>₹0</Text>
            <Text style={[S.statHint, { color: "#a9c8e6" }]}>
              Every trip adds up
            </Text>
          </View>
          <View style={S.stat}>
            <Text style={S.statLabel}>COMPLETED TRIPS</Text>
            <Text style={S.statValue}>0</Text>
            <Text style={S.statHint}>Delivering with care</Text>
          </View>
        </View>
        <Card>
          <Text style={S.tag}>RIDER PARTNER</Text>
          <Text style={S.h2}>
            {status === "approved"
              ? "Your next opportunity"
              : "Become a WeLoad24 rider"}
          </Text>
          <Text style={S.sub}>
            {status === "approved"
              ? "Go online to discover nearby delivery requests."
              : "Flexible hours. Clear trip earnings. A few details and you’re ready to apply."}
          </Text>
          {status === "approved" ? (
            <>
              <Btn label={riderOnline ? "Go offline" : "Go online"} secondary={riderOnline} onPress={() => toggleRiderOnline(!riderOnline)} />
              <Btn label={`View delivery requests${riderTasks.length ? ` (${riderTasks.length})` : ""}`} onPress={() => go("tasks")} />
            </>
          ) : (
            <Btn label="Complete KYC onboarding" onPress={() => go("kyc")} />
          )}
        </Card>
        <Card>
          <Text style={S.h2}>Rider support</Text>
          <Text style={S.sub}>Get help with trips, account or KYC.</Text>
          <View style={S.row}>
            <View style={S.flex}>
              <Btn label="Chat" secondary onPress={() => go("chat")} />
            </View>
            <View style={S.flex}>
              <Btn label="Call" secondary onPress={() => go("call")} />
            </View>
          </View>
        </Card>
      </>
    );
  else if (screen === "locations")
    content = (
      <>
        {title("BOOK A DELIVERY · 01 / 04", "From here to there.", "Add the exact addresses for a smooth handover.")}
        <Text style={S.addressHint}>Pin both locations on the map, then add the exact flat/house number and a landmark so the rider can find the right gate.</Text>
        {(["pickup", "drop"] as AddressTarget[]).map((target) => {
          const isPickup = target === "pickup";
          const label = isPickup ? "Pickup" : "Drop-off";
          const address = isPickup ? pickup : drop;
          const setAddress = isPickup ? setPickup : setDrop;
          const flat = isPickup ? pickupFlat : dropFlat;
          const setFlat = isPickup ? setPickupFlat : setDropFlat;
          const landmark = isPickup ? pickupLandmark : dropLandmark;
          const setLandmark = isPickup ? setPickupLandmark : setDropLandmark;
          const contactName = isPickup ? pickupContactName : dropContactName;
          const setContactName = isPickup ? setPickupContactName : setDropContactName;
          const contactPhone = isPickup ? pickupContactPhone : dropContactPhone;
          const setContactPhone = isPickup ? setPickupContactPhone : setDropContactPhone;
          return <Card key={target}>
            <View style={S.addressHeader}><Text style={S.addressTitle}>{label} location</Text><Pressable style={S.mapButton} onPress={() => setAddressPicker(target)}><Text style={S.mapButtonText}>Open map</Text></Pressable></View>
            <Text style={S.addressHint}>Search an address or move the pin to the exact entrance.</Text>
            <Field label="Street / sector / building" value={address} onChange={setAddress} placeholder="Building, street, sector" />
            <View style={S.row}>
              <View style={S.flex}><Field label="Flat / house no." value={flat} onChange={setFlat} placeholder="e.g. A-204" /></View>
              <View style={S.flex}><Field label="Landmark" value={landmark} onChange={setLandmark} placeholder="Near metro gate" /></View>
            </View>
            <View style={S.row}>
              <View style={S.flex}><Field label="Contact name" value={contactName} onChange={setContactName} placeholder="Receiver / sender" /></View>
              <View style={S.flex}><Field label="Contact phone" value={contactPhone} onChange={setContactPhone} placeholder="10-digit number" numeric /></View>
            </View>
            <View style={S.row}>
              <View style={S.flex}><Btn label={addressBusy ? "Finding…" : "Find on map"} secondary onPress={() => geocodeAddress(target)} /></View>
              <View style={S.flex}><Btn label="Use current location" secondary onPress={() => useDeviceLocation(target)} /></View>
            </View>
            <Text style={S.addressPreview}>{addressPreview(target)}</Text>
            <Text style={S.addressBadge}>✓ Map pin ready · {isPickup ? `${pickupCoordinates.latitude.toFixed(4)}, ${pickupCoordinates.longitude.toFixed(4)}` : `${dropCoordinates.latitude.toFixed(4)}, ${dropCoordinates.longitude.toFixed(4)}`}</Text>
          </Card>;
        })}
        <Btn label="Continue to parcel details" onPress={() => pickup.trim() && drop.trim() ? go("parcel") : fail("Add both pickup and drop addresses.")} />
        {addressPicker && <AddressMapPicker visible title={`${addressPicker === "pickup" ? "Pickup" : "Drop-off"} pin`} initialRegion={{ ...(addressPicker === "pickup" ? pickupCoordinates : dropCoordinates), latitudeDelta: 0.012, longitudeDelta: 0.012 }} onClose={() => setAddressPicker(null)} onSelect={async (latitude, longitude) => { setAddressCoordinates(addressPicker, latitude, longitude); setAddressPicker(null); try { const places = await Location.reverseGeocodeAsync({ latitude, longitude }); const place = places[0]; const formatted = place ? [place.name, place.street, place.subregion || place.city, place.region].filter(Boolean).join(", ") : "Pinned location"; setAddressCoordinates(addressPicker, latitude, longitude, formatted); } catch { /* keep the selected coordinates when reverse geocoding is unavailable */ } }} />}
      </>
    );
  else if (screen === "parcel")
    content = (
      <>
        {title("BOOK A DELIVERY · 02 / 04", "What’s in the parcel?", "A few details help us find the right ride.")}
        <Card><Text style={S.h2}>Parcel category</Text><Chips values={["Documents", "Clothes", "Electronics", "Gifts", "Other"]} value={category} onChange={setCategory} /><Field label="Approx. weight (kg)" value={weight} onChange={setWeight} placeholder="Enter parcel weight" numeric /><Text style={S.sub}>Pack your parcel securely. Prohibited or hazardous goods are not accepted.</Text><Btn label="Choose your ride" onPress={() => weight.trim() ? go("vehicle") : fail("Enter the parcel weight first.")} /></Card>
      </>
    );
  else if (screen === "vehicle")
    content = (
      <>
        {title("BOOK A DELIVERY · 03 / 04", "The right ride, at the right time.")}
        <Card><View style={S.vehicleList}>{[{name:"2-wheeler",meta:"Up to 20 kg",price:"₹89",Icon:Bike,color:"#f06b14"},{name:"3-wheeler",meta:"Up to 500 kg",price:"₹249",Icon:Truck,color:"#21649a"},{name:"Pickup",meta:"Up to 700 kg",price:"₹399",Icon:CarFront,color:"#3d8063"},{name:"Truck",meta:"Up to 1,500 kg",price:"₹699",Icon:Truck,color:"#9b5b28"}].map(({name,meta,price,Icon,color}) => <Pressable key={name} onPress={() => setVehicle(name)} style={[S.vehicleOption, vehicle === name && S.vehicleOptionSelected]}><View style={S.vehicleIllustration}><Icon size={36} color={color} /></View><View style={S.vehicleInfo}><Text style={S.vehicleName}>{name}</Text><Text style={S.vehicleMeta}>{meta}</Text></View><Text style={S.buttonText}>{price}</Text></Pressable>)}</View><Text style={[S.h2, { marginTop: 20 }]}>When should we pick it up?</Text><Chips values={["Now", "Schedule later"]} value={schedule} onChange={setSchedule} /><Btn label="Review delivery" onPress={() => go("review")} /></Card>
      </>
    );
  else if (screen === "review")
    content = (
      <>
        {title("BOOK A DELIVERY · 04 / 04", "All set for the road.", "One last look before we get moving.")}
          <Card><Text style={S.h2}>Delivery summary</Text><Text style={S.sub}>{addressPreview("pickup")} → {addressPreview("drop")}{"\n"}{category} · {vehicle} · {weight || "—"} kg · {schedule}</Text><Text style={S.h2}>Payment method</Text><Chips values={["UPI", "Card", "Cash"]} value={paymentMethod} onChange={setPaymentMethod} /><Btn label={loading ? "Creating booking…" : "Confirm booking"} onPress={async () => {
            setLoading(true);
            try {
              const pickupPayload = addressDetails("pickup");
              const dropPayload = addressDetails("drop");
              const quote = await api<{ quote_id: string }>("/quotes", { method: "POST", body: JSON.stringify({ pickup: pickupPayload, drop: dropPayload, vehicle_type: vehicle, category, weight_kg: Number(weight), payment_method: paymentMethod === "Cash" ? "cod" : "online" }) });
              const created = await api<{ id: string }>("/orders", { method: "POST", body: JSON.stringify({ pickup: pickupPayload, drop: dropPayload, vehicle_type: vehicle, category, weight_kg: Number(weight), payment_method: paymentMethod === "Cash" ? "cod" : "online", quote_id: quote.quote_id, idempotency_key: `mobile-${Date.now()}-${Math.random().toString(36).slice(2)}` }) });
              setCurrentOrderId(created.id);
              await api("/payments/create", { method: "POST", body: JSON.stringify({ order_id: created.id, method: paymentMethod === "Cash" ? "cod" : "online" }) });
              setStage(0);
              go("tracking");
            } catch (e: any) {
              fail(e?.message || "Could not create booking.");
            } finally {
              setLoading(false);
            }
          }} /></Card>
      </>
    );
  else if (screen === "tracking")
    content = (
      <>
          {title(currentOrderId ? `DELIVERY #${currentOrderId.slice(0, 8).toUpperCase()}` : "DELIVERY", stage >= 4 ? "Made it. With care." : "Your parcel, on the move.")}
        <Card>{["Finding a rider", "Rider on the way", "Parcel picked up", "On the way to receiver", "Delivered"].map((v, i) => <Text key={v} style={[S.sub, i <= stage && S.green]}>{i <= stage ? "✓ " : "○ "}{v}</Text>)}{trackingStale && <Text style={S.error}>Rider location is temporarily stale. Delivery status is unchanged.</Text>}{trackingState?.status === "no_rider_found" && <Text style={S.error}>No rider found yet. Please retry or contact support.</Text>}{stage < 4 ? <Btn label="Refresh delivery status" onPress={refreshTracking} /> : <Btn label="Need help with this delivery" secondary onPress={() => go("support")} />}<Btn label="Cancel delivery" secondary onPress={async () => { try { await api(`/orders/${currentOrderId}/cancel`, { method: "POST", body: JSON.stringify({ idempotency_key: `cancel-${currentOrderId}-${Date.now()}`, reason: "Cancelled by customer" }) }); await refreshTracking(); } catch (e: any) { fail(e?.message || "Could not cancel delivery."); } }} /></Card>
      </>
    );
  else if (screen === "tasks")
    content = <><Text style={S.tag}>RIDER MODE</Text><Text style={S.h1}>Your delivery requests</Text>{riderActiveOrders.map((order) => <Card key={`active-${order.id}`}><Text style={S.tag}>ACTIVE DELIVERY · {order.status.replaceAll("_", " ")}</Text><Text style={S.h2}>₹{order.estimated_fare}</Text><Text style={S.sub}>Order #{order.id.slice(0, 8).toUpperCase()}</Text>{order.status === "rider_assigned" && <Btn label="Arrived at pickup" onPress={() => riderTransition(order.id, "arrive-pickup")} />}{order.status === "rider_arriving" && <Btn label="Verify pickup OTP" onPress={() => riderTransition(order.id, "pickup-verification", "123456")} />}{order.status === "in_transit" && <Btn label="Arrived at drop" onPress={() => riderTransition(order.id, "arrive-drop")} />}{order.status === "delivery_attempted" && <Btn label="Verify delivery OTP" onPress={() => riderTransition(order.id, "delivery-verification", "123456")} />}</Card>)}{riderTasks.length === 0 ? <Card><Text style={S.h2}>No live requests</Text><Text style={S.sub}>{riderOnline ? "We are checking nearby deliveries." : "Go online to receive nearby delivery requests."}</Text></Card> : riderTasks.map((task) => <Card key={task.offer_id}><Text style={S.tag}>{task.vehicle_type} · {task.weight_kg || "—"} kg</Text><Text style={S.h2}>₹{task.estimated_fare}</Text><Text style={S.sub}>{task.pickup?.address || "Pickup"} → {task.drop_area || "Drop-off"}{task.receiver_name ? `\nReceiver: ${task.receiver_name} ${task.receiver_phone_masked || ""}` : ""}</Text><Btn label={riderBusy ? "Processing…" : "Accept delivery"} onPress={() => acceptRiderTask(task)} /><Btn label="Reject" secondary onPress={async () => { try { await api(`/rider/offers/${task.offer_id}/reject`, { method: "POST" }); await refreshRiderTasks(); } catch (e: any) { fail(e?.message || "Could not reject offer."); } }} /></Card>)} </>;
  else if (screen === "earnings")
    content = <><Text style={S.tag}>RIDER MODE</Text><Text style={S.h1}>Every mile adds up.</Text>{riderEarnings.length === 0 ? <Card><Text style={S.h2}>No earnings yet</Text><Text style={S.sub}>Earnings are recorded after delivery verification.</Text></Card> : riderEarnings.map((earning) => <Card key={earning.id}><Text style={S.h2}>₹{earning.net_amount}</Text><Text style={S.sub}>Order #{earning.order_id.slice(0, 8).toUpperCase()} · {earning.status.replaceAll("_", " ")}</Text></Card>)}</>;
  else if (screen === "payments")
    content = <><Text style={S.tag}>CUSTOMER MODE</Text><Text style={S.h1}>Payments & receipts</Text>{paymentsLoading ? <Card><Text style={S.sub}>Loading your payments…</Text></Card> : payments.length === 0 ? <Card><Text style={S.h2}>No payments yet</Text><Text style={S.sub}>Payment records for your deliveries will appear here.</Text></Card> : payments.map((payment) => <Card key={payment.payment_id}><Text style={S.h2}>₹{payment.amount}</Text><Text style={S.sub}>{payment.method.toUpperCase()} · {payment.status.replaceAll("_", " ")} · Order #{payment.order_id.slice(0, 8).toUpperCase()}</Text></Card>)}</>;
  else if (screen === "orders")
    content = (
      <>
        <Text style={S.tag}>CUSTOMER MODE</Text>
        <Text style={S.h1}>Your deliveries</Text>
        {ordersLoading ? <Card><Text style={S.sub}>Loading your orders…</Text></Card> : orders.length === 0 ? <Card><Text style={S.h2}>No deliveries yet</Text><Text style={S.sub}>Your confirmed bookings will appear here.</Text></Card> : orders.map((order) => <Card key={order.id}><View style={S.row}><View style={S.flex}><Text style={S.h2}>Delivery #{order.id.slice(0, 8).toUpperCase()}</Text><Text style={S.sub}>{order.vehicle_type} · {order.payment_method.toUpperCase()} · ₹{order.estimated_fare}</Text></View><Text style={S.green}>{order.status.replaceAll("_", " ")}</Text></View><Btn label="View tracking" secondary onPress={() => { setCurrentOrderId(order.id); go("tracking"); }} /></Card>)}
      </>
    );
  else if (screen === "profile")
    content = (
      <>
        <Text style={S.tag}>{role === "rider" ? "RIDER MODE" : "CUSTOMER MODE"}</Text>
        <Text style={S.h1}>Your account</Text>
        <Card>
          <View style={S.profileHero}>
            <View style={S.profileAvatarLarge}>
              {profileAvatar ? <Image source={{ uri: profileAvatar }} style={S.profileAvatarImage} /> : <Text style={S.profileAvatarText}>{(profileName || accountName).slice(0, 1).toUpperCase()}</Text>}
            </View>
            <View style={S.profileMeta}>
              <Text style={S.profileMetaName}>{profileName || accountName}</Text>
              <Text style={S.profileMetaRole}>{role === "rider" ? "Rider partner" : "Customer"}</Text>
              <Pressable accessibilityLabel="Choose profile photo" onPress={chooseProfileAvatar} style={S.avatarButton}><Text style={S.avatarButtonText}>Choose from gallery</Text></Pressable>
            </View>
          </View>
        </Card>
        <Card>
          <Text style={S.h2}>Personal details</Text>
          <Field label="Full name" value={profileName} onChange={setProfileName} placeholder="Enter your name" />
          <Field label="Email address" value={profileEmail} onChange={setProfileEmail} placeholder="you@example.com" />
          <View style={S.detailRow}><Text style={S.detailLabel}>Mobile number</Text><Text style={S.detailValue}>{phone ? `+91 ${phone}` : "Not available"}</Text></View>
          <View style={S.detailRow}><Text style={S.detailLabel}>Account type</Text><Text style={S.detailValue}>{role === "rider" ? "Rider partner" : "Customer"}</Text></View>
          <Btn label={profileSaving ? "Saving…" : "Save profile details"} disabled={profileSaving} onPress={async () => {
            if (!profileName.trim()) return fail("Enter your full name.");
            if (profileEmail && !/^\S+@\S+\.\S+$/.test(profileEmail)) return fail("Enter a valid email address.");
            setProfileSaving(true);
            try {
              const updated = await api<{ name?: string | null; email?: string | null }>("/me/profile", { method: "PATCH", body: JSON.stringify({ name: profileName.trim(), email: profileEmail.trim() || null }) });
              setProfileName(updated.name || profileName.trim());
              setProfileEmail(updated.email || "");
              Alert.alert("Profile saved", "Your account details were updated.");
            } catch (e: any) {
              fail(e?.message || "Could not save profile details.");
            } finally {
              setProfileSaving(false);
            }
          }} />
        </Card>
        <Card>
          <Text style={S.h2}>Account preferences</Text>
          <Text style={S.sub}>Your phone number is verified through OTP. Profile changes are saved to your WeLoad24 account.</Text>
          <Btn label="Sign out" secondary onPress={() => { setSigned(false); setAccessToken(null); go("login"); }} />
        </Card>
      </>
    );
  else if (screen === "support")
    content = (
      <>
        {title(
          "SUPPORT CENTRE",
          "We are here for you.",
          "Select chat or call for customer and rider assistance.",
        )}
        {support}
        <Card>
          <Text style={S.h2}>Topics</Text>
          <Chips
            values={["Delivery", "Payment", "KYC", "Account"]}
            value="Delivery"
            onChange={() => {}}
          />
        </Card>
      </>
    );
  else if (screen === "chat")
    content = (
      <>
        {title(
          "LIVE CHAT",
          "Chat with support.",
          "Support replies are simulated in this app build.",
        )}
        {messages.map((m, i) => (
          <Card key={i}>
            <Text style={S.sub}>{m}</Text>
          </Card>
        ))}
        {messages.length === 0 && (
          <Card>
            <Text style={S.sub}>Support: Hello! How can we help?</Text>
          </Card>
        )}
        <Card>
          <Field
            label="Message"
            value={chat}
            onChange={setChat}
            placeholder="Type your message"
          />
          <Btn
            label="Send message"
            onPress={() =>
              chat.trim()
                ? (setMessages([
                    ...messages,
                    "You: " + chat,
                    "Support: Thanks, we will help shortly.",
                  ]),
                  setChat(""))
                : fail("Type a message first.")
            }
          />
          {error && <Text style={S.error}>{error}</Text>}
        </Card>
      </>
    );
  else if (screen === "call")
    content = (
      <>
        {title(
          "CALL SUPPORT",
          "Talk to our team.",
          "Call option is available for both account types.",
        )}
        {support}
        <Card>
          <Text style={S.h2}>+91 1800 123 2400</Text>
          <Text style={S.sub}>
            Request a callback from WeLoad24 support.
          </Text>
          <Btn
            label="Request support call"
            onPress={async () => {
              try {
                await api("/support/calls", { method: "POST", body: JSON.stringify({ order_id: currentOrderId || null }) });
                Alert.alert("Support call requested", "Our team will call you shortly.");
              } catch (e: any) {
                fail(e?.message || "Could not request a support call.");
              }
            }}
          />
        </Card>
      </>
    );
  else if (screen === "kyc")
    content = (
      <>
        {title(
          "RIDER KYC",
          "Complete KYC before onboarding.",
          "Your application will be reviewed manually in the WeLoad24 web dashboard.",
        )}
        {status === "rejected" && (
          <Card>
            <Text style={S.red}>
              KYC rejected. Update details and apply again.
            </Text>
          </Card>
        )}
        {status === "pending" && (
          <Card>
            <Text style={S.tag}>APPLICATION SUBMITTED</Text>
            <Text style={S.sub}>
              Your details and documents have been sent to the admin web
              dashboard for manual review.
            </Text>
          </Card>
        )}
        <Card>
          <Text style={S.h2}>Personal details</Text>
          <Field
            label="Full name"
            value={kyc.name}
            onChange={(v) => set("name", v)}
          />
          <Field
            label="Email address"
            value={kyc.email}
            onChange={(v) => set("email", v)}
          />
          <Field
            label="Mobile number"
            value={kyc.phone}
            onChange={(v) => set("phone", v)}
            numeric
          />
          <Field
            label="Mobile OTP"
            value={kyc.phoneOtp}
            onChange={(v) => set("phoneOtp", v)}
            numeric
          />
          <Btn
            label={kyc.phoneOk ? "Mobile verified" : "Verify mobile OTP"}
            secondary
            onPress={() => (kyc.phone === phone && kyc.phoneOtp === demoOtp ? set("phoneOk", true) : fail(`Enter demo OTP ${demoOtp} and use your login mobile number.`))}
          />
          <Field
            label="Email OTP"
            value={kyc.emailOtp}
            onChange={(v) => set("emailOtp", v)}
            numeric
          />
          <Btn
            label={kyc.emailOk ? "Email verified" : "Verify email OTP"}
            secondary
            onPress={() => (kyc.emailOtp === demoOtp ? set("emailOk", true) : fail(`Enter demo OTP ${demoOtp}.`))}
          />
        </Card>
        <Card>
          <Text style={S.h2}>Identity documents</Text>
          <Field
            label="Aadhaar number"
            value={kyc.aadhar}
            onChange={(v) => set("aadhar", v)}
            numeric
          />
          <Btn
            label={
              kyc.docs.aadharFront
                ? "Aadhaar front attached"
                : "Upload Aadhaar front"
            }
            secondary
            onPress={() => upload("aadharFront")}
          />
          <Btn
            label={
              kyc.docs.aadharBack
                ? "Aadhaar back attached"
                : "Upload Aadhaar back"
            }
            secondary
            onPress={() => upload("aadharBack")}
          />
          <Field
            label="PAN number"
            value={kyc.pan}
            onChange={(v) => set("pan", v)}
          />
          <Btn
            label={
              kyc.docs.panFront ? "PAN front attached" : "Upload PAN front"
            }
            secondary
            onPress={() => upload("panFront")}
          />
          <Btn
            label={kyc.docs.panBack ? "PAN back attached" : "Upload PAN back"}
            secondary
            onPress={() => upload("panBack")}
          />
          <Field
            label="Driving licence number"
            value={kyc.dl}
            onChange={(v) => set("dl", v)}
          />
          <Btn
            label={kyc.docs.dlPhoto ? "DL photo attached" : "Upload DL photo"}
            secondary
            onPress={() => upload("dlPhoto")}
          />
        </Card>
        <Card>
          <Text style={S.h2}>Emergency contacts</Text>
          <Field
            label="Contact 1 name"
            value={kyc.contact1Name}
            onChange={(v) => set("contact1Name", v)}
          />
          <Field
            label="Contact 1 number"
            value={kyc.contact1No}
            onChange={(v) => set("contact1No", v)}
            numeric
          />
          <Field
            label="Contact 1 relation"
            value={kyc.contact1Relation}
            onChange={(v) => set("contact1Relation", v)}
          />
          <Field
            label="Contact 2 name"
            value={kyc.contact2Name}
            onChange={(v) => set("contact2Name", v)}
          />
          <Field
            label="Contact 2 number"
            value={kyc.contact2No}
            onChange={(v) => set("contact2No", v)}
            numeric
          />
          <Field
            label="Contact 2 relation"
            value={kyc.contact2Relation}
            onChange={(v) => set("contact2Relation", v)}
          />
          {error && <Text style={S.error}>{error}</Text>}
          <Btn
            label="Apply for KYC approval"
            onPress={async () => {
              const ok =
                kyc.name &&
                /^\S+@\S+\.\S+$/.test(kyc.email) &&
                /^\d{10}$/.test(kyc.phone) &&
                kyc.phoneOk &&
                kyc.emailOk &&
                kyc.aadhar &&
                kyc.pan &&
                kyc.dl &&
                [
                  "aadharFront",
                  "aadharBack",
                  "panFront",
                  "panBack",
                  "dlPhoto",
                ].every((k) => kyc.docs[k]) &&
                kyc.contact1Name &&
                /^\d{10}$/.test(kyc.contact1No) &&
                kyc.contact1Relation &&
                kyc.contact2Name &&
                /^\d{10}$/.test(kyc.contact2No) &&
                kyc.contact2Relation;
              if (ok) {
                try {
                  await api("/rider/kyc", { method: "POST", body: JSON.stringify({ name: kyc.name, email: kyc.email, phone: kyc.phone, aadhaar_last4: kyc.aadhar.slice(-4), pan: kyc.pan, dl_number: kyc.dl, emergency_contacts: [{ name: kyc.contact1Name, phone: kyc.contact1No, relation: kyc.contact1Relation }, { name: kyc.contact2Name, phone: kyc.contact2No, relation: kyc.contact2Relation }] }) });
                  setStatus("pending");
                  Alert.alert("KYC submitted", "Application sent to admin web dashboard.");
                } catch (e: any) {
                  fail(e?.message || "Could not submit KYC.");
                }
              } else
                fail(
                  "Complete all fields, verify both OTPs and attach all documents.",
                );
            }}
          />
        </Card>
      </>
    );
  function nav(s: Screen, label: string) {
    return (
      <Pressable onPress={() => go(s)} style={{ alignItems: "center" }}>
        <Text style={S.navText}>{label}</Text>
      </Pressable>
    );
  }
  return (
    <View style={S.root}>
      {header}
      <KeyboardAvoidingView
        style={S.flex}
        behavior={Platform.OS === "ios" ? "padding" : undefined}
      >
        <ScrollView contentContainerStyle={S.scroll}>{content}</ScrollView>
        {signed && (
          <View style={[S.nav, { transform: [{ translateY: -6 }] }]}>
            {nav(role === "rider" ? status === "approved" ? "rider" : "kyc" : "customer", "Home")}
            {nav(role === "rider" ? "tasks" : "orders", role === "rider" ? "Tasks" : "Orders")}
            {nav(role === "rider" ? "earnings" : "payments", role === "rider" ? "Earnings" : "Payments")}
            {nav("support", "Support")}
            {nav("profile", "Profile")}
          </View>
        )}
      </KeyboardAvoidingView>
      {accountOpen && (
        <Pressable
          accessibilityLabel="Close account"
          onPress={() => setAccountOpen(false)}
          style={[
            S.overlay,
            { position: "absolute", left: 0, right: 0, top: 0, bottom: 0 },
          ]}
        >
          <Pressable
            onPress={(e) => e.stopPropagation()}
            style={S.accountSheet}
          >
            <Text style={S.accountTitle}>{accountName}</Text>
            <Text style={S.accountLine}>
              {role === "rider" ? "Rider partner account" : "Customer account"}
            </Text>
            <Text style={S.accountLine}>
              {phone ? `+91 ${phone}` : "Mobile number not set"}
            </Text>
            <Pressable
              onPress={() => {
                setAccountOpen(false);
                setSigned(false);
                go("login");
              }}
            >
              <Text style={S.closeText}>Sign out</Text>
            </Pressable>
          </Pressable>
        </Pressable>
      )}
    </View>
  );
}
