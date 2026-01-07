import React, { useEffect } from "react";
import { theme } from "antd";
import { FragmentProps } from "../../props/fragment";


const { useToken } = theme;

/** Fragment */
const Fragment = (props: FragmentProps) => {
   const { token } = useToken();
    useEffect(() => {
        props.setProps({ token });
    }, [token]);
    return <>{props.children}</>;
};

export default Fragment;