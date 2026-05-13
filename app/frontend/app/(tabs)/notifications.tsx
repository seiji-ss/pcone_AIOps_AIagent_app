import React, { useState, useEffect, useCallback } from 'react';
import {
  View,
  Text,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  Modal,
  ScrollView,
  Pressable,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { IncidentNotification, SEVERITY_COLOR, SEVERITY_LABEL } from '../../types';
import { notificationStore } from '../_layout';
import NotificationItem from '../../components/NotificationItem';

export default function NotificationsScreen() {
  const insets = useSafeAreaInsets();
  const [notifications, setNotifications] = useState<IncidentNotification[]>([]);
  const [selected, setSelected] = useState<IncidentNotification | null>(null);

  // notificationStoreの変更を購読
  useEffect(() => {
    const sync = () => setNotifications([...notificationStore.notifications]);
    sync();
    notificationStore.listeners.push(sync);
    return () => {
      notificationStore.listeners = notificationStore.listeners.filter((l) => l !== sync);
    };
  }, []);

  const handleSelect = useCallback((n: IncidentNotification) => {
    notificationStore.markRead(n.id);
    setSelected(n);
  }, []);

  const handleDelete = useCallback((id: string) => {
    notificationStore.remove(id);
  }, []);

  const unreadCount = notifications.filter((n) => !n.isRead).length;

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      {/* ヘッダー */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>通知</Text>
        {unreadCount > 0 && (
          <TouchableOpacity
            onPress={() => notificationStore.markAllRead()}
            style={styles.readAllBtn}
          >
            <Text style={styles.readAllText}>全件既読</Text>
          </TouchableOpacity>
        )}
      </View>

      {notifications.length === 0 ? (
        <View style={styles.empty}>
          <Ionicons name="notifications-off-outline" size={64} color="#D1D5DB" />
          <Text style={styles.emptyTitle}>通知はありません</Text>
          <Text style={styles.emptySubtitle}>
            インシデントが発生すると{'\n'}ここに通知が届きます
          </Text>
        </View>
      ) : (
        <FlatList
          data={notifications}
          keyExtractor={(item) => item.id}
          renderItem={({ item }) => (
            <NotificationItem
              notification={item}
              onPress={handleSelect}
              onDelete={handleDelete}
            />
          )}
          contentContainerStyle={styles.list}
          showsVerticalScrollIndicator={false}
        />
      )}

      {/* 詳細モーダル */}
      <Modal visible={!!selected} animationType="slide" presentationStyle="pageSheet">
        {selected && (
          <View style={styles.modal}>
            <View style={styles.modalHeader}>
              <TouchableOpacity onPress={() => setSelected(null)} style={styles.closeBtn}>
                <Ionicons name="close" size={24} color="#111827" />
              </TouchableOpacity>
              <Text style={styles.modalTitle}>通知詳細</Text>
              <View style={{ width: 40 }} />
            </View>

            <ScrollView contentContainerStyle={styles.modalContent}>
              {/* 重要度バッジ */}
              <View style={[styles.badge, { backgroundColor: SEVERITY_COLOR[selected.severity] + '20' }]}>
                <View style={[styles.badgeDot, { backgroundColor: SEVERITY_COLOR[selected.severity] }]} />
                <Text style={[styles.badgeText, { color: SEVERITY_COLOR[selected.severity] }]}>
                  重要度: {SEVERITY_LABEL[selected.severity]}
                </Text>
              </View>

              <Text style={styles.detailTitle}>{selected.title}</Text>
              <Text style={styles.detailDate}>
                {selected.receivedAt.toLocaleString('ja-JP')}
              </Text>
              <Text style={styles.detailId}>ID: {selected.id}</Text>

              <View style={styles.section}>
                <Text style={styles.sectionLabel}>概要</Text>
                <Text style={styles.sectionBody}>{selected.body}</Text>
              </View>

              <View style={styles.section}>
                <Text style={styles.sectionLabel}>メール本文</Text>
                <ScrollView
                  style={styles.emailBox}
                  nestedScrollEnabled
                  showsVerticalScrollIndicator
                >
                  <Text style={styles.emailText}>{selected.emailBody}</Text>
                </ScrollView>
              </View>
            </ScrollView>
          </View>
        )}
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F9FAFB' },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 14,
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  headerTitle: { fontSize: 18, fontWeight: '700', color: '#111827' },
  readAllBtn: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    backgroundColor: '#EFF6FF',
    borderRadius: 14,
  },
  readAllText: { fontSize: 13, color: '#2563EB', fontWeight: '600' },
  list: { padding: 12, gap: 8 },
  empty: { flex: 1, alignItems: 'center', justifyContent: 'center', gap: 12 },
  emptyTitle: { fontSize: 18, fontWeight: '600', color: '#6B7280' },
  emptySubtitle: { fontSize: 14, color: '#9CA3AF', textAlign: 'center', lineHeight: 22 },
  modal: { flex: 1, backgroundColor: '#FFFFFF' },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 14,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  closeBtn: { width: 40, height: 40, alignItems: 'center', justifyContent: 'center' },
  modalTitle: { fontSize: 17, fontWeight: '700', color: '#111827' },
  modalContent: { padding: 20, gap: 16 },
  badge: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    gap: 6,
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 20,
  },
  badgeDot: { width: 8, height: 8, borderRadius: 4 },
  badgeText: { fontSize: 13, fontWeight: '600' },
  detailTitle: { fontSize: 20, fontWeight: '700', color: '#111827' },
  detailDate: { fontSize: 13, color: '#6B7280' },
  detailId: {
    fontSize: 12,
    color: '#9CA3AF',
    backgroundColor: '#F3F4F6',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    alignSelf: 'flex-start',
  },
  section: { gap: 8 },
  sectionLabel: { fontSize: 14, fontWeight: '600', color: '#374151' },
  sectionBody: {
    fontSize: 15,
    color: '#4B5563',
    backgroundColor: '#F9FAFB',
    padding: 14,
    borderRadius: 10,
    lineHeight: 22,
  },
  emailBox: {
    maxHeight: 300,
    backgroundColor: '#F9FAFB',
    borderRadius: 10,
    padding: 14,
  },
  emailText: { fontSize: 13, color: '#374151', fontFamily: 'Courier', lineHeight: 20 },
});
