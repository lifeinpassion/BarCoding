/**
 * Authentication utilities
 */

export const getToken = () => {
  return localStorage.getItem('access_token');
};

export const setToken = (token) => {
  localStorage.setItem('access_token', token);
};

export const removeToken = () => {
  localStorage.removeItem('access_token');
};

export const getUser = () => {
  const userStr = localStorage.getItem('user');
  return userStr ? JSON.parse(userStr) : null;
};

export const setUser = (user) => {
  localStorage.setItem('user', JSON.stringify(user));
};

export const removeUser = () => {
  localStorage.removeItem('user');
};

export const isAuthenticated = () => {
  return !!getToken();
};

export const logout = () => {
  removeToken();
  removeUser();
  window.location.href = '/login';
};

export const hasRole = (role) => {
  const user = getUser();
  return user && user.role === role;
};

export const isAdmin = () => hasRole('admin');
export const isSupervisor = () => hasRole('supervisor');
export const isWarehouseStaff = () => hasRole('warehouse_staff');
