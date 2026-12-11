import { useCallback, useEffect, useState } from "react";
import {
  FlatList,
  Pressable,
  RefreshControl,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { approvalTitle, describeApproval, type PendingApproval } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { Panel } from "../components/Panel";
import type { MobileApi } from "../lib/api";
import { colors } from "../lib/theme";

type ApprovalsScreenProps = {
  api: MobileApi;
};

export function ApprovalsScreen({ api }: ApprovalsScreenProps) {
  const [items, setItems] = useState<PendingApproval[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async () => {
    try {
      setError(null);
      setItems(await api.listApprovals());
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Failed to load approvals");
    }
  }, [api]);

  useEffect(() => {
    void load();
  }, [load]);

  async function onRefresh() {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }

  async function onApprove(id: number) {
    setBusyId(id);
    try {
      await api.approve(id);
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Approve failed");
    } finally {
      setBusyId(null);
    }
  }

  async function onReject(id: number) {
    setBusyId(id);
    try {
      await api.reject(id);
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Reject failed");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <Panel title="Approvals" subtitle="Confirm side-effecting actions before they run.">
      {error ? <Text style={styles.error}>{error}</Text> : null}
      <FlatList
        data={items}
        keyExtractor={(item) => String(item.id)}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => void onRefresh()} />}
        ListEmptyComponent={
          <View style={styles.empty}>
            <Text style={styles.emptyText}>No pending approvals.</Text>
          </View>
        }
        contentContainerStyle={styles.list}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.action}>{approvalTitle(item.action_type)}</Text>
            <Text style={styles.meta}>Approval #{item.id}</Text>
            {describeApproval(item.action_type, item.payload).fields.map((field) => (
              <View key={`${item.id}-${field.label}`} style={styles.field}>
                <Text style={styles.fieldLabel}>{field.label}</Text>
                <Text style={styles.fieldValue}>{field.value}</Text>
              </View>
            ))}
            <View style={styles.row}>
              <Pressable
                disabled={busyId === item.id}
                onPress={() => void onApprove(item.id)}
                style={[styles.button, styles.approve]}
              >
                <Text style={styles.approveText}>Approve</Text>
              </Pressable>
              <Pressable
                disabled={busyId === item.id}
                onPress={() => void onReject(item.id)}
                style={[styles.button, styles.reject]}
              >
                <Text style={styles.rejectText}>Reject</Text>
              </Pressable>
            </View>
          </View>
        )}
      />
    </Panel>
  );
}

const styles = StyleSheet.create({
  list: { gap: 12, paddingBottom: 16, flexGrow: 1 },
  empty: {
    borderWidth: 1,
    borderStyle: "dashed",
    borderColor: "rgba(18, 22, 15, 0.15)",
    borderRadius: 16,
    padding: 16,
  },
  emptyText: { color: colors.ink700, fontSize: 13 },
  error: { color: colors.copper600, marginBottom: 10, fontSize: 12 },
  card: {
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.1)",
    borderRadius: 16,
    backgroundColor: "rgba(255,255,255,0.75)",
    padding: 12,
  },
  action: { fontSize: 15, fontWeight: "700", color: colors.ink900 },
  meta: { marginTop: 4, fontSize: 11, color: colors.ink700 },
  field: {
    marginTop: 10,
    padding: 10,
    borderRadius: 12,
    backgroundColor: "rgba(18, 22, 15, 0.05)",
  },
  fieldLabel: {
    fontSize: 10,
    fontWeight: "700",
    color: colors.ink700,
    textTransform: "uppercase",
  },
  fieldValue: {
    marginTop: 4,
    fontSize: 13,
    lineHeight: 18,
    color: colors.ink900,
  },
  row: { marginTop: 12, flexDirection: "row", gap: 8 },
  button: {
    flex: 1,
    borderRadius: 12,
    paddingVertical: 10,
    alignItems: "center",
  },
  approve: { backgroundColor: colors.moss600 },
  reject: {
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.15)",
    backgroundColor: "transparent",
  },
  approveText: { color: colors.mist50, fontWeight: "600", fontSize: 13 },
  rejectText: { color: colors.ink800, fontWeight: "600", fontSize: 13 },
});

