export interface ApiUsageStats {
  period_days: number;
  total_requests: number;
  errors_4xx: number;
  errors_5xx: number;
  latency_p95_ms: number;
  top_endpoints: { path: string; count: number }[];
  daily_requests: { date: string; count: number }[];
}
