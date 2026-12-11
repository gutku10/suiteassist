import { useEffect, useMemo, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";
import { NavigationContainer, DefaultTheme } from "@react-navigation/native";
import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { useBriefingNotifications } from "./src/hooks/useBriefingNotifications";
import { createMobileApi } from "./src/lib/api";
import { getUserId, loadSession } from "./src/lib/session";
import { colors } from "./src/lib/theme";
import { ApprovalsScreen } from "./src/screens/ApprovalsScreen";
import { BriefingsScreen } from "./src/screens/BriefingsScreen";
import { ChatScreen } from "./src/screens/ChatScreen";
import { SettingsScreen } from "./src/screens/SettingsScreen";

const Tab = createBottomTabNavigator();

const navTheme = {
  ...DefaultTheme,
  colors: {
    ...DefaultTheme.colors,
    background: "transparent",
    card: colors.mist50,
    text: colors.ink900,
    border: "rgba(18, 22, 15, 0.1)",
    primary: colors.moss600,
  },
};

export default function App() {
  const [ready, setReady] = useState(false);
  const [apiEpoch, setApiEpoch] = useState(0);
  const api = useMemo(() => createMobileApi(), [apiEpoch]);
  const { unseenCount, banner, markBriefingsSeen, dismissBanner } =
    useBriefingNotifications(api, ready);

  useEffect(() => {
    void loadSession().then(() => setReady(true));
  }, []);

  if (!ready) {
    return (
      <View style={styles.boot}>
        <ActivityIndicator color={colors.moss600} />
        <Text style={styles.bootText}>Loading SuiteAssist…</Text>
      </View>
    );
  }

  return (
    <SafeAreaProvider>
      <View style={styles.root}>
        <StatusBar style="dark" />
        <SafeAreaView style={styles.safe} edges={["top"]}>
          <View style={styles.header}>
            <Text style={styles.brand}>SuiteAssist</Text>
            <Text style={styles.tagline}>
              Mobile client for the same gateway identity as web and extension.
            </Text>
            <Text style={styles.user}>Signed in as {getUserId()}</Text>
          </View>
          {banner ? (
            <View style={styles.banner}>
              <Pressable onPress={() => void markBriefingsSeen()} style={styles.bannerPress}>
                <Text style={styles.bannerText}>{banner}</Text>
              </Pressable>
              <Pressable onPress={dismissBanner}>
                <Text style={styles.bannerDismiss}>Dismiss</Text>
              </Pressable>
            </View>
          ) : null}
          <NavigationContainer theme={navTheme}>
            <Tab.Navigator
              screenOptions={{
                headerShown: false,
                tabBarActiveTintColor: colors.mist50,
                tabBarInactiveTintColor: colors.ink800,
                tabBarActiveBackgroundColor: colors.ink900,
                tabBarStyle: styles.tabBar,
                tabBarItemStyle: styles.tabItem,
                tabBarLabelStyle: styles.tabLabel,
              }}
            >
              <Tab.Screen name="Chat">{() => <ChatScreen api={api} />}</Tab.Screen>
              <Tab.Screen name="Approvals">
                {() => <ApprovalsScreen api={api} />}
              </Tab.Screen>
              <Tab.Screen
                name="Briefings"
                listeners={{
                  tabPress: () => {
                    void markBriefingsSeen();
                  },
                }}
                options={{
                  tabBarBadge: unseenCount > 0 ? unseenCount : undefined,
                }}
              >
                {() => <BriefingsScreen api={api} />}
              </Tab.Screen>
              <Tab.Screen name="Settings">
                {() => (
                  <SettingsScreen
                    api={api}
                    onSessionChanged={() => setApiEpoch((value) => value + 1)}
                  />
                )}
              </Tab.Screen>
            </Tab.Navigator>
          </NavigationContainer>
        </SafeAreaView>
      </View>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
    backgroundColor: colors.mist100,
  },
  safe: {
    flex: 1,
    paddingHorizontal: 12,
  },
  header: {
    marginBottom: 10,
    marginTop: 4,
    paddingHorizontal: 4,
  },
  brand: {
    fontSize: 30,
    fontWeight: "700",
    color: colors.ink950,
  },
  tagline: {
    marginTop: 4,
    fontSize: 13,
    lineHeight: 18,
    color: colors.ink700,
  },
  user: {
    marginTop: 8,
    fontSize: 12,
    color: colors.ink700,
  },
  banner: {
    marginBottom: 10,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: "rgba(63, 86, 55, 0.2)",
    backgroundColor: "rgba(63, 86, 55, 0.1)",
    paddingHorizontal: 12,
    paddingVertical: 10,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 8,
  },
  bannerPress: { flex: 1 },
  bannerText: { color: colors.ink900, fontSize: 12, fontWeight: "600" },
  bannerDismiss: { color: colors.ink700, fontSize: 11 },
  tabBar: {
    backgroundColor: "rgba(244, 241, 232, 0.95)",
    borderTopColor: "rgba(18, 22, 15, 0.1)",
    height: 64,
    paddingBottom: 8,
    paddingTop: 8,
  },
  tabItem: {
    borderRadius: 14,
    marginHorizontal: 6,
  },
  tabLabel: {
    fontSize: 12,
    fontWeight: "600",
  },
  boot: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: colors.mist50,
    gap: 10,
  },
  bootText: {
    color: colors.ink700,
    fontSize: 13,
  },
});
