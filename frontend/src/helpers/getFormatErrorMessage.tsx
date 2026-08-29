import axios from "axios";

export const getFormatErrorMessage = (error: unknown) => {
  if (axios.isAxiosError(error)) {
    if (error.response) {
      return error.response.data?.detail ?? "Failed to get formats.";
    }

    return "Unable to connect to the server.";
  }

  return "Something went wrong.";
};