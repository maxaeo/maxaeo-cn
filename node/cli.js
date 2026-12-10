#!/usr/bin/env node
// maxaeo-cn platforms | maxaeo-cn ask "问题" -p doubao,deepseek --brand 品牌名 | maxaeo-cn get <task_id>
process.env.MAXAEO_REGION ||= "cn";
const { run } = await import("maxaeo/cli");
process.exit(await run(process.argv.slice(2)));
