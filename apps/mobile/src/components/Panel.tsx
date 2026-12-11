import type { ReactNode } from "react";
import { StyleSheet, Text, View } from "react-native";
import { colors } from "../lib/theme";

type PanelProps = {
  title: string;
  subtitle?: string;
  children: ReactNode;
};

export function Panel({ title, subtitle, children }: PanelProps) {
  return (
    <View style={styles.panel}>
      <Text style={styles.title}>{title}</Text>
      {subtitle ? <Text style={styles.subtitle}>{subtitle}</Text> : null}
      <View style={styles.body}>{children}</View>
    </View>
  );
}

const styles = StyleSheet.create({
  panel: {
    flex: 1,
    backgroundColor: "rgba(244, 241, 232, 0.92)",
    borderRadius: 22,
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.1)",
    padding: 16,
  },
  title: {
    fontSize: 28,
    fontWeight: "700",
    color: colors.ink950,
  },
  subtitle: {
    marginTop: 4,
    fontSize: 13,
    color: colors.ink700,
    lineHeight: 18,
  },
  body: {
    flex: 1,
    marginTop: 16,
  },
});
