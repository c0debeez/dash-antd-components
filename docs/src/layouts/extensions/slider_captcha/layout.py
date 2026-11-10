import dash_antd_components as dac

from ...spec import DemoSpec


def basic():
    return dac.SliderCaptcha(id="captcha-basic", style={"maxWidth": 360})


def form():
    return dac.Form(
        [
            dac.FormItem(
                dac.SliderCaptcha(id="captcha-field"),
                name="confirmation",
                rules=[{"type": "enum", "enum": [True], "message": "请完成滑动验证"}],
            ),
            dac.Space(
                [
                    dac.Button("提交", htmlType="submit", type="primary"),
                    dac.Button("重置", htmlType="reset"),
                ]
            ),
            dac.Highlight(id="captcha-form-output", language="json", style={"marginTop": 16}),
        ],
        id="captcha-form",
        initialValues={"confirmation": False},
        style={"maxWidth": 360},
    )


def customized():
    return dac.Flex(
        [
            dac.SliderCaptcha(icon=dac.Icon(icon="arrow-right-outlined"), styles={"root": {"borderRadius": 0}}),
            dac.SliderCaptcha(dir="rtl", text="向左拖动完成验证"),
            dac.SliderCaptcha(disabled=True),
        ],
        vertical=True,
        gap="middle",
        style={"maxWidth": 360},
    )


def sizes():
    return dac.Flex(
        [dac.SliderCaptcha(size=size) for size in ("small", "medium", "large")],
        vertical=True,
        gap="middle",
        style={"maxWidth": 360},
    )


FORM_CALLBACK = """@app.callback(
    Output("captcha-form-output", "code"),
    Input("captcha-form", "values"),
)
def show_confirmation(values):
    return json.dumps(values, ensure_ascii=False, indent=2)
"""

DEMOS = (
    DemoSpec("captcha-basic", "slider-captcha", "基础使用", "拖到末端完成验证，未完成时释放会回弹。", basic, source="dash"),
    DemoSpec("captcha-sizes", "slider-captcha", "尺寸", "提供三种尺寸，默认跟随 ConfigProvider。", sizes, source="dash"),
    DemoSpec(
        "captcha-form",
        "slider-captcha",
        "表单校验",
        "使用布尔字段校验、提交及重置。",
        form,
        python_preamble="import json",
        python_callback=FORM_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "captcha-customized", "slider-captcha", "自定义与禁用", "自定义图标和样式，支持从右向左拖动。", customized, source="dash"
    ),
)
