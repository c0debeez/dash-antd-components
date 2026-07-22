import { useEffect, useMemo, useRef } from "react";
import useToken from "antd/es/theme/useToken";
import { ThemeTokenProps } from "props/compound";
import { sanitizeForDash } from "utils/antd";

/** Exposes theme.useToken as Dash state. */
const ThemeToken = (props: ThemeTokenProps) => {
    const [, rawToken, hashId] = useToken();
    const token = useMemo(() => {
        const selectedToken =
            props.tokenKeys === undefined
                ? rawToken
                : Object.fromEntries(
                      props.tokenKeys
                          .filter((key) => Object.prototype.hasOwnProperty.call(rawToken, key))
                          .map((key) => [key, rawToken[key as keyof typeof rawToken]])
                  );
        return sanitizeForDash(selectedToken) as NonNullable<ThemeTokenProps["token"]>;
    }, [props.tokenKeys, rawToken]);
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
