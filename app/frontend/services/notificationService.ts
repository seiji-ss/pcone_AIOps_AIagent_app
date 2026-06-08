import * as Notifications from 'expo-notifications';
import * as Device from 'expo-device';
import { Platform } from 'react-native';
import { IncidentNotification } from '../types';

const API_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:3000';

// 通知の表示設定（フォアグラウンドでも表示）
Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowAlert: true,
    shouldPlaySound: true,
    shouldSetBadge: true,
    shouldShowBanner: true,
    shouldShowList: true,
  }),
});

// デバイストークン取得 & サーバー登録
export async function registerForPushNotifications(): Promise<string | null> {
  if (!Device.isDevice) {
    console.warn('Push通知は実機のみ対応しています');
    return null;
  }

  const { status: existingStatus } = await Notifications.getPermissionsAsync();
  let finalStatus = existingStatus;

  if (existingStatus !== 'granted') {
    const { status } = await Notifications.requestPermissionsAsync();
    finalStatus = status;
  }

  if (finalStatus !== 'granted') {
    console.warn('Push通知の権限が拒否されました');
    return null;
  }

  // ネイティブのデバイスPushトークンを取得（iOS = APNsトークン）。
  // Expo Push Service を経由せず、バックエンドから APNs へ直接配信する方式。
  // ※ Expo Go では取得できないため、development build（実機）が必須。
  const tokenData = await Notifications.getDevicePushTokenAsync();
  if (tokenData.type !== 'ios') {
    console.warn(`このビルドはAPNs方式（iOS）専用です: type=${tokenData.type}`);
  }
  // iOSではAPNsトークンが16進文字列で返る
  const token = tokenData.data as string;

  // iOSはAndroidチャンネル設定不要だが、Android用に設定
  if (Platform.OS === 'android') {
    await Notifications.setNotificationChannelAsync('incidents', {
      name: 'インシデント通知',
      importance: Notifications.AndroidImportance.MAX,
      vibrationPattern: [0, 250, 250, 250],
      lightColor: '#EF4444',
    });
  }

  // バックエンドにトークンを登録
  try {
    await fetch(`${API_URL}/api/devices`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        token,
        platform: Platform.OS,
        registeredAt: new Date().toISOString(),
      }),
    });
  } catch (e) {
    console.error('デバイストークン登録失敗:', e);
  }

  return token;
}

// 受信した通知データをIncidentNotification型に変換
export function parseNotificationData(
  data: Record<string, unknown>
): IncidentNotification {
  return {
    id: (data.incidentId as string) ?? String(Date.now()),
    title: (data.title as string) ?? '通知',
    body: (data.body as string) ?? '',
    emailBody: (data.emailBody as string) ?? (data.body as string) ?? '',
    severity: (data.severity as IncidentNotification['severity']) ?? 'normal',
    receivedAt: new Date(),
    isRead: false,
  };
}
