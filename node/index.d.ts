export * from "maxaeo";
import { MaxAEO as Core, ClientOptions } from "maxaeo";
export declare const VERSION_CN: string;
export declare const SIGNUP: string;
/** 默认 region "cn"（maxaeo.cn）；同一个 Key 国内站、国际站都能用。 */
export declare class MaxAEO extends Core {
  constructor(opts?: ClientOptions);
}
export default MaxAEO;
