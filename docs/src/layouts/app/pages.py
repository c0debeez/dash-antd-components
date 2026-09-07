"""Fallback page layouts."""

import dash_antd_components as dac

from ...utils.i18n import text


def _not_found(locale="zh-cn", get_relative_path=lambda path: path):
    return dac.Result(
        status="404",
        title="404",
        subTitle=text("not_found", locale),
        extra=dac.Button(
            [
                dac.Icon(icon="home-outlined"),
                text("back_home", locale),
            ],
            type="primary",
            href=get_relative_path("/"),
        ),
    )
