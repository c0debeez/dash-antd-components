import React from "react";
import { CardMetaProps } from "props/dataDisplay/CardMeta";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCardMeta = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/CardMeta")
);

/** Card metadata block. */
const CardMeta = (props: CardMetaProps) => (
    <AsyncBoundary
        componentName="CardMeta"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCardMeta {...props} />
    </AsyncBoundary>
);

export default CardMeta;
