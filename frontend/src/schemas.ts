import { z } from "zod";
export const BenchmarkResponseSchema = z.object({ total_peers: z.number(), fx_source: z.string(), results: z.array(z.object({ company: z.string(), sector: z.string(), revenue_usd: z.number(), ebitda_margin_pct: z.number(), sector_avg_margin_pct: z.number(), tier: z.enum(["TOP_QUARTILE", "AT_PAR", "UNDERPERFORMING"]) })), latency_ms: z.number() });
export type BenchmarkResponse = z.infer<typeof BenchmarkResponseSchema>;
