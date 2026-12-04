"""扩展仓库模板示例：演示配置模型与 ``run()`` 执行逻辑。

``extension_id`` 必须与 ``extension.json`` 中的 ``extension_id`` 一致；
展示名、说明与字段文案放在 ``locales/*.json``。
"""
import time
from typing import Literal

from pydantic import BaseModel, Field

from SRACore.extension import BaseExtension, extension


class HelloWorldConfig(BaseModel):
    message: str = Field(default="Hello World!")
    repeat: int = Field(default=1)
    delay: float = Field(default=0.0)
    say: bool = Field(default=False)
    name: Literal["Bob", "Alice"] = "Bob"


@extension(extension_id="HelloWorldExample")
class HelloWorldExtension(BaseExtension[HelloWorldConfig]):
    """打印一条可配置的消息。"""

    def run(self) -> bool:
        if self.config.say:
            print(f"{self.config.name}: {self.config.message}")
        else:
            for _ in range(self.config.repeat):
                print(self.config.message)
                if self.config.delay > 0:
                    time.sleep(self.config.delay)
        return True
