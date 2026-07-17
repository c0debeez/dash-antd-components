import { useEffect, useRef } from "react";
import useToken from "antd/es/theme/useToken";
import { ThemeTokenProps } from "props/compound";
import { sanitizeForDash } from "utils/antd";
/** Exposes theme.useToken as Dash state. */
const ThemeToken = (props: ThemeTokenProps) => {
    const [, rawToken, hashId] = useToken();
    const token = sanitizeForDash(rawToken);
    const serialized = JSON.stringify([token, hashId]);
    const previous = useRef("");
    useEffect(() => {
        if (serialized !== previous.current) {
            previous.current = serialized;
            props.setProps?.({ token, hashId, n_changes: (props.n_changes || 0) + 1 });
        }
    }, [hashId, props, serialized, token]);
    return null;
};
export default ThemeToken;
