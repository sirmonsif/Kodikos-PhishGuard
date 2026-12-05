export const getToken = () => sessionStorage.getItem("token");
export const setToken = (t) =>
  t ? sessionStorage.setItem("token", t) : sessionStorage.removeItem("token");

export async function api(path, { method = "GET", body } = {}) {
  const isForm = body instanceof FormData;
  const headers = isForm ? {} : { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers.Authorization = `Token ${token}`;
  const res = await fetch(`/api/${path}`, {
    method, headers, body: isForm ? body : body && JSON.stringify(body),
  });
  if (res.status === 401 && token) {
    setToken(null);
    window.location.reload();
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const msg = data ? Object.values(data).flat().join(" ") : `Error ${res.status}`;
    throw new Error(msg);
  }
  return data;
}

export async function download(path, filename) {
  const res = await fetch(`/api/${path}`, { headers: { Authorization: `Token ${getToken()}` } });
  if (!res.ok) throw new Error("This file is not available.");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(await res.blob());
  link.download = filename;
  link.click();
  URL.revokeObjectURL(link.href);
}
