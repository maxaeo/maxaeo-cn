// maxaeo-cn：MaxAEO 开放 API 国内版客户端，默认走 maxaeo.cn，报错提示中文。
// 用代码拿豆包、DeepSeek、腾讯元宝、Kimi、千问等 AI 网页端的真实回答、引用来源和搜索词。
import { MaxAEO as Core, AuthenticationError } from "maxaeo";
export * from "maxaeo";

export const VERSION_CN = "0.1.0";
export const SIGNUP = "新账号送 100 点：https://maxaeo.cn/developers/?utm_source=npm&utm_medium=sdk-cn";

export class MaxAEO extends Core {
  constructor(opts = {}) {
    const key = (opts.apiKey || process.env.MAXAEO_API_KEY || "").trim();
    if (!key) throw new AuthenticationError(1030, "缺少 API Key：传 apiKey 或设置环境变量 MAXAEO_API_KEY。" + SIGNUP, "Missing API key");
    super({ region: "cn", ...opts });
  }
}
export default MaxAEO;
