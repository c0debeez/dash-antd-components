import React, { useEffect, useMemo, useRef } from "react";
import theme from "antd/es/theme";
import { FragmentProps } from "props/extensions/Fragment";
import { sanitizeForDash } from "utils/antd";

const { useToken } = theme;

/** DOM-free container that exposes the nearest Ant Design theme tokens to Dash. */
const Fragment = ({ setProps, children }: FragmentProps) => {
    const { token: _token } = useToken();
    const token = useMemo(() => sanitizeForDash(_token) as FragmentProps["token"], [_token]);
    const serializedToken = JSON.stringify(token);
    const previousToken = useRef("");
    const setPropsRef = useRef(setProps);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        if (serializedToken !== previousToken.current) {
            previousToken.current = serializedToken;
            setPropsRef.current?.({ token });
        }
    }, [serializedToken, token]);

    return <>{children}</>;
};

export default Fragment;
