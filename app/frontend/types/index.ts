// チャット関連
export type MessageRole = 'user' | 'assistant';

export interface Message {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: Date;
  isLoading?: boolean;
}

// 通知関連
export type IncidentSeverity = 'high' | 'medium' | 'low' | 'normal';

export interface IncidentNotification {
  id: string;
  title: string;
  body: string;
  emailBody: string;
  severity: IncidentSeverity;
  receivedAt: Date;
  isRead: boolean;
}

export const SEVERITY_LABEL: Record<IncidentSeverity, string> = {
  high:   '高',
  medium: '中',
  low:    '低',
  normal: '通常',
};

export const SEVERITY_COLOR: Record<IncidentSeverity, string> = {
  high:   '#EF4444',
  medium: '#F97316',
  low:    '#EAB308',
  normal: '#6B7280',
};
