export interface AnswerRequest {
  prompt?: string;
  prompts?: string[];
  engines: string[];
  samples?: number;
  country?: string;
  region?: string;
  screenshot?: boolean;
  thinking?: boolean;
  archive?: boolean;
  webhook_url?: string;
}
export interface Source {
  url: string;
  title: string | null;
  /** true: the answer cites it. false: only found. null: the platform does not say. */
  cited: boolean | null;
  [field: string]: unknown;
}
export interface Result {
  text: string;
  markdown: string | null;
  sources: Source[] | null;
  citations: { id?: string; url: string; [field: string]: unknown }[] | null;
  search_queries: string[] | null;
  shopping_cards: { title: string; [field: string]: unknown }[] | null;
  region: string | null;
  captured_at: string | null;
  [field: string]: unknown;
}
export interface Answer {
  answer_id: string;
  engine: string;
  question_no: number;
  sample: number;
  status: "queued" | "processing" | "completed" | "failed";
  outcome: "pending" | "answered" | "refused" | "no_answer" | "failed";
  error: string | null;
  charged_micros: number;
  result: Result | null;
  [field: string]: unknown;
}
export interface Task {
  task_id: string;
  status: "queued" | "processing" | "completed" | "partial" | "failed";
  requests: Answer[];
  next_offset?: number | null;
  [field: string]: unknown;
}
export interface Quote {
  max_price_usd: number;
  max_price_micros: number;
  answer_count: number;
  [field: string]: unknown;
}
export interface SubmitOptions {
  /** The most the task may cost, in USD. */
  maxPrice: number;
  /** Pass your own to resend safely after a crash. */
  idempotencyKey?: string;
}
export interface WaitOptions {
  /** Milliseconds between checks. */
  interval?: number;
  /** Milliseconds before giving up. The task itself keeps running. */
  timeout?: number;
}
export declare class AskPullError extends Error {
  status: number;
  code: string;
}
export declare class OverBudget extends Error {
  quote: number;
  maxPrice: number;
}
export declare class AskPull {
  constructor(options?: { apiKey?: string; baseUrl?: string; timeout?: number; retries?: number });
  baseUrl: string;
  timeout: number;
  retries: number;
  request<T = any>(method: string, path: string, body?: unknown, options?: { headers?: Record<string, string>; auth?: boolean }): Promise<T>;
  platforms(): Promise<{ id: string; price_micros: number; [field: string]: unknown }[]>;
  quote(request: AnswerRequest): Promise<Quote>;
  submit(request: AnswerRequest, options: SubmitOptions): Promise<{ task_id: string; status_url: string; [field: string]: unknown }>;
  task(taskId: string, offset?: number): Promise<Task>;
  wait(taskId: string, options?: WaitOptions): Promise<Task>;
  answers(taskId: string): AsyncGenerator<Answer>;
  ask(request: AnswerRequest, options: SubmitOptions & WaitOptions): Promise<Answer[]>;
  visibility(report: {
    task_ids: string[];
    brand: string;
    aliases?: string[];
    exclude?: string[];
    domains?: string[];
    competitors?: (string | { brand: string; aliases?: string[]; exclude?: string[] })[];
  }): Promise<any>;
}
