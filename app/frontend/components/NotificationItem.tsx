import React, { useRef } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  Animated,
  PanResponder,
  Dimensions,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { IncidentNotification, SEVERITY_COLOR, SEVERITY_LABEL } from '../types';

interface Props {
  notification: IncidentNotification;
  onPress: (n: IncidentNotification) => void;
  onDelete: (id: string) => void;
}

const SCREEN_WIDTH = Dimensions.get('window').width;
const DELETE_THRESHOLD = -80;

export default function NotificationItem({ notification, onPress, onDelete }: Props) {
  const translateX = useRef(new Animated.Value(0)).current;
  const color = SEVERITY_COLOR[notification.severity];

  const panResponder = useRef(
    PanResponder.create({
      onMoveShouldSetPanResponder: (_, g) => Math.abs(g.dx) > 5,
      onPanResponderMove: (_, g) => {
        if (g.dx < 0) translateX.setValue(g.dx);
      },
      onPanResponderRelease: (_, g) => {
        if (g.dx < DELETE_THRESHOLD) {
          Animated.timing(translateX, {
            toValue: -SCREEN_WIDTH,
            duration: 200,
            useNativeDriver: true,
          }).start(() => onDelete(notification.id));
        } else {
          Animated.spring(translateX, {
            toValue: 0,
            useNativeDriver: true,
          }).start();
        }
      },
    })
  ).current;

  const timeAgo = (date: Date) => {
    const diff = (Date.now() - date.getTime()) / 1000;
    if (diff < 60) return `${Math.floor(diff)}秒前`;
    if (diff < 3600) return `${Math.floor(diff / 60)}分前`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}時間前`;
    return `${Math.floor(diff / 86400)}日前`;
  };

  return (
    <View style={styles.wrapper}>
      {/* 削除背景 */}
      <View style={styles.deleteBackground}>
        <Ionicons name="trash" size={22} color="#FFFFFF" />
        <Text style={styles.deleteText}>削除</Text>
      </View>

      <Animated.View
        style={[styles.card, { transform: [{ translateX }] }]}
        {...panResponder.panHandlers}
      >
        <TouchableOpacity
          activeOpacity={0.8}
          onPress={() => onPress(notification)}
          style={styles.inner}
        >
          {/* 重要度ライン */}
          <View style={[styles.severityLine, { backgroundColor: color }]} />

          <View style={styles.content}>
            <View style={styles.topRow}>
              <Text
                style={[styles.title, !notification.isRead && styles.titleUnread]}
                numberOfLines={1}
              >
                {notification.title}
              </Text>
              <Text style={styles.time}>{timeAgo(notification.receivedAt)}</Text>
            </View>

            <Text style={styles.body} numberOfLines={2}>
              {notification.body}
            </Text>

            <View style={styles.bottomRow}>
              <View style={[styles.badge, { backgroundColor: color + '20' }]}>
                <View style={[styles.badgeDot, { backgroundColor: color }]} />
                <Text style={[styles.badgeLabel, { color }]}>
                  {SEVERITY_LABEL[notification.severity]}
                </Text>
              </View>
              {!notification.isRead && <View style={styles.unreadDot} />}
            </View>
          </View>
        </TouchableOpacity>
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { borderRadius: 12, overflow: 'hidden' },
  deleteBackground: {
    position: 'absolute',
    right: 0,
    top: 0,
    bottom: 0,
    width: 80,
    backgroundColor: '#EF4444',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 4,
    borderRadius: 12,
  },
  deleteText: { color: '#FFFFFF', fontSize: 11, fontWeight: '600' },
  card: { backgroundColor: '#FFFFFF', borderRadius: 12 },
  inner: { flexDirection: 'row', overflow: 'hidden', borderRadius: 12 },
  severityLine: { width: 4 },
  content: { flex: 1, padding: 14, gap: 6 },
  topRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  title: { flex: 1, fontSize: 15, color: '#374151', marginRight: 8 },
  titleUnread: { fontWeight: '700', color: '#111827' },
  time: { fontSize: 12, color: '#9CA3AF' },
  body: { fontSize: 13, color: '#6B7280', lineHeight: 20 },
  bottomRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  badge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 10,
    alignSelf: 'flex-start',
  },
  badgeDot: { width: 6, height: 6, borderRadius: 3 },
  badgeLabel: { fontSize: 11, fontWeight: '600' },
  unreadDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: '#2563EB' },
});
