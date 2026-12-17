/** Trigger a browser download without leaving the current Dash route. */
export const downloadDataUrl = (dataUrl: string, filename: string) => {
    const link = document.createElement("a");
    link.style.display = "none";
    link.href = dataUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
};

/** Download a Blob and release its temporary object URL after dispatch. */
export const downloadBlob = (blob: Blob, filename: string) => {
    const objectUrl = URL.createObjectURL(blob);
    downloadDataUrl(objectUrl, filename);
    window.setTimeout(() => URL.revokeObjectURL(objectUrl), 100);
};

export const downloadRemoteDataUrl = async (dataUrl: string, filename: string, isCurrent: () => boolean) => {
    const response = await fetch(dataUrl);
    if (!response.ok) throw new Error(`Download failed with status ${response.status}.`);
    const blob = await response.blob();
    if (isCurrent()) downloadBlob(blob, filename);
};
