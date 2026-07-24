import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { fetchViolations, updateViolation } from "../services/violationService";

export function useViolations(filters = {}) {
  return useQuery({
    queryKey: ["violations", filters],
    queryFn: () => fetchViolations(filters),
    keepPreviousData: true,
  });
}

export function useUpdateViolation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ violationId, payload }) => updateViolation(violationId, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["violations"] });
    },
  });
}
