export * from "maxaeo";
import { MaxAEO as Core, ClientOptions, Task, Mention as CoreMention } from "maxaeo";
export declare const VERSION_CN: string;
export declare const SIGNUP: string;

export type MediaCardType = "image" | "video" | "product" | "ranking" | "other";
export interface MediaCardItem {
  title?: string;
  url?: string;
  /** 可能带签名，过一段时间会失效 */
  imageUrl?: string;
  source?: string;
  author?: string;
  duration?: string | number;
  price?: string;
  rating?: string | number;
  publishTime?: string;
  description?: string;
  [key: string]: unknown;
}
export interface MediaCard {
  type: MediaCardType;
  platformType?: string;
  /** 占位符原文，如 "[](@replace=doubao_app_1)"，出现在正文里表示卡片插在这 */
  anchor?: string;
  items: MediaCardItem[];
}
export interface Product {
  title: string;
  price: string;
  /** 店铺名（卡片的 source） */
  shop: string;
  url: string;
  image_url: string;
  description: string;
  anchor: string;
  /** 这张卡的占位符是正文里第几个卡片位（从 1 起）；正文里没有时为 null */
  position: number | null;
}
export interface Mention extends CoreMention {
  /** 标题或店铺名含这个名字的商品卡标题 */
  cards: string[];
}

/** 默认 region "cn"（maxaeo.cn）；同一个 Key 国内站、国际站都能用。 */
export declare class MaxAEO extends Core {
  constructor(opts?: ClientOptions);
  static mediaCards(task: Task, opts?: { type?: MediaCardType }): MediaCard[];
  static products(task: Task): Product[];
  static answerText(task: Task, opts?: { cards?: "strip" | "keep" | "inline" }): string;
}
export declare function mentions(task: Task, names: string[], opts?: { includeCards?: boolean }): Record<string, Mention>;
/** "94 券后价" → "¥94 券后价" */
export declare function formatPrice(price: unknown): string;
export default MaxAEO;
