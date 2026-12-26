export interface Payment {
  id: string;
  amount: number;
  status: string;
}

export async function loadPayment(paymentId: string): Promise<Payment> {
  const response = await fetch(`/payments/${paymentId}`);
  return (await response.json()) as Payment;
}
