import type { TransferProps as BaseTransferProps } from "props/shared/antd";
import type { FunctionProps } from "props/shared/common";

export interface TransferProps extends BaseTransferProps {
    /** Named function that renders a list using Ant Design's list render props. Return undefined for the default list. */
    listRender?: FunctionProps;
}
