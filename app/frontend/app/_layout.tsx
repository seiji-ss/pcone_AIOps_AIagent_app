import { Tabs } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import * as Notifications from 'expo-notifications';
import { Subscription } from 'expo-modules-core';
import { Ionicons } from '@expo/vector-icons';
import { registerForPushNotifications, parseNotificationData } from '../services/notificationService';
import { IncidentNotification } from '../types';

const API_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:3000';
// グローバルな通知ストア（シンプルな実装）
export const notificationStore: {
  notifications: IncidentNotification[];
  listeners: Array<() => void>;
  add: (n: IncidentNotification) => void;
  markRead: (id: string) => void;
  markAllRead: () => void;
  remove: (id: string) => void;
} = {
  notifications: [],
  listeners: [],
  add(n) {
    this.notifications = [n, ...this.notifications];
    this.listeners.forEach((l) => l());
  },
  markRead(id) {
    this.notifications = this.notifications.map((n) =>
      n.id === id ? { ...n, isRead: true } : n
    );
    this.listeners.forEach((l) => l());
  },
  markAllRead() {
    this.notifications = this.notifications.map((n) => ({ ...n, isRead: true }));
    this.listeners.forEach((l) => l());
  },
  remove(id) {
    this.notifications = this.notifications.filter((n) => n.id !== id);
    this.listeners.forEach((l) => l());
  },
};

export default function RootLayout() {
  const [unreadCount, setUnreadCount] = useState(0);
  const notificationListener = useRef<Subscription>();
  const responseListener = useRef<Subscription>();

  useEffect(() => {
    // Push通知の権限取得 & トークン登録
    registerForPushNotifications();
      
    const polling = setInterval(async () => {
        try {
            const res = await fetch(`${API_URL}/api/notify/pending`);
            const data = await res.json();
            for (const notif of data.notifications ?? []) {
                await Notifications.scheduleNotificationAsync({
                    content: { title: notif.title, body: notif.body, data: notif },
                    trigger: null, // 即時表示
                });
            }
        } catch (_) {}
    }, 5000);

    // 通知受信時（フォアグラウンド）
    notificationListener.current = Notifications.addNotificationReceivedListener(
      (notification) => {
        const data = notification.request.content.data as Record<string, unknown>;
        const n = parseNotificationData({
          ...data,
          title: notification.request.content.title ?? '通知',
          body: notification.request.content.body ?? '',
        });
        notificationStore.add(n);
      }
    );

    // 通知タップ時
    responseListener.current = Notifications.addNotificationResponseReceivedListener(
      (response) => {
        const data = response.notification.request.content.data as Record<string, unknown>;
        const n = parseNotificationData({
          ...data,
          title: response.notification.request.content.title ?? '通知',
          body: response.notification.request.content.body ?? '',
        });
        notificationStore.add(n);
      }
    );

    // 未読数の監視
    const unsubscribe = () => {
      setUnreadCount(
        notificationStore.notifications.filter((n) => !n.isRead).length
      );
    };
    notificationStore.listeners.push(unsubscribe);

    return () => {
      clearInterval(polling);
      notificationListener.current?.remove();
      responseListener.current?.remove();
      notificationStore.listeners = notificationStore.listeners.filter(
        (l) => l !== unsubscribe
      );
    };
  }, []);

  return (
    <Tabs
      screenOptions={{
        tabBarActiveTintColor: '#2563EB',
        tabBarInactiveTintColor: '#9CA3AF',
        tabBarStyle: {
          backgroundColor: '#FFFFFF',
          borderTopColor: '#F3F4F6',
          borderTopWidth: 1,
        },
        headerStyle: { backgroundColor: '#FFFFFF' },
        headerShadowVisible: false,
        headerTitleStyle: { fontWeight: '700', fontSize: 18, color: '#111827' },
      }}
    >
      <Tabs.Screen
        name="(tabs)/index"
        options={{
          title: 'チャット',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="chatbubble-ellipses" size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="(tabs)/notifications"
        options={{
          title: '通知',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="notifications" size={size} color={color} />
          ),
          tabBarBadge: unreadCount > 0 ? unreadCount : undefined,
        }}
      />
    </Tabs>
  );
}
