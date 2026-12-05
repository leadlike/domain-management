import { redact } from './secrets';

export type ErrorCode =
  | 'INVALID_PAYLOAD' | 'UNAUTHENTICATED' | 'FORBIDDEN_BRAND_SCOPE' | 'ENTITY_OR_BRAND_NOT_FOUND'
  | 'PLATFORM_NOT_YET_ENABLED' | 'NOT_IMPLEMENTED' | 'INTERNAL_ORCHESTRATOR_ERROR';

const CATALOGUE: Record<ErrorCode, { http: number; category: string; retryable: boolean; action: string }> = {
  INVALID_PAYLOAD: { http: 400, category: 'VALIDATION', retryable: false, action: 'FIX_PAYLOAD' },
  UNAUTHENTICATED: { http: 401, category: 'AUTH_OR_CONNECTION', retryable: false, action: 'CHECK_CREDENTIALS' },
  FORBIDDEN_BRAND_SCOPE: { http: 403, category: 'PERMISSION', retryable: false, action: 'REQUEST_BRAND_SCOPE' },
  ENTITY_OR_BRAND_NOT_FOUND: { http: 404, category: 'NOT_FOUND', retryable: false, action: 'FIX_PAYLOAD' },
  PLATFORM_NOT_YET_ENABLED: { http: 422, category: 'VALIDATION', retryable: false, action: 'WAIT_FOR_ROLLOUT' },
  NOT_IMPLEMENTED: { http: 501, category: 'INTERNAL', retryable: false, action: 'NONE' },
  INTERNAL_ORCHESTRATOR_ERROR: { http: 500, category: 'INTERNAL', retryable: true, action: 'RETRY_LATER' },
};

export class ApiError extends Error {
  constructor(public code: ErrorCode, message: string, public details: { field?: string; issue: string }[] = []) {
    super(message);
  }
}


export function errorResponse(err: ApiError, requestId: string): Response {
  const c = CATALOGUE[err.code];
  const body = {
    error: {
      code: err.code,
      category: c.category,
      http_status: c.http,
      message: redact(err.message),
      details: err.details.map((d) => ({ ...d, issue: redact(d.issue) })),
      retryable: c.retryable,
      recommended_action: c.action,
      request_id: requestId,
      timestamp: new Date().toISOString(),
    },
  };
  return json(body, c.http, { 'X-Request-Id': requestId });
}

export function json(body: unknown, status = 200, headers: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(body, null, 2), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', ...headers },
  });
}
