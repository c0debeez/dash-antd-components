import React, { useEffect } from "react";
import { theme } from "antd";
import { FragmentProps } from "../../props/fragment";

const { useToken } = theme;

/** Fragment */
const Fragment = ({ setProps, children }: FragmentProps) => {
    const { token: _token } = useToken();
    useEffect(() => {
        if (setProps) {
            setProps({ token: _token });
        }
    }, [_token, setProps]);
    return <>{children}</>;
};

export default Fragment;
