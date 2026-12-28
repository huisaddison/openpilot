#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_err_fun(double *nom_x, double *delta_x, double *out_3017604028717924853);
void car_inv_err_fun(double *nom_x, double *true_x, double *out_1772099677321893314);
void car_H_mod_fun(double *state, double *out_5239471260823400923);
void car_f_fun(double *state, double dt, double *out_3829740710653814883);
void car_F_fun(double *state, double dt, double *out_1480485281180357931);
void car_h_25(double *state, double *unused, double *out_9010823630362580593);
void car_H_25(double *state, double *unused, double *out_8303580987701485853);
void car_h_24(double *state, double *unused, double *out_6798668737388841498);
void car_H_24(double *state, double *unused, double *out_2700488493019349443);
void car_h_30(double *state, double *unused, double *out_5798470915092948673);
void car_H_30(double *state, double *unused, double *out_5785248029194237226);
void car_h_26(double *state, double *unused, double *out_7646599890955757298);
void car_H_26(double *state, double *unused, double *out_6401659767134009539);
void car_h_27(double *state, double *unused, double *out_1632041009551295388);
void car_H_27(double *state, double *unused, double *out_3440703444080032654);
void car_h_29(double *state, double *unused, double *out_6249231641202753797);
void car_H_29(double *state, double *unused, double *out_6125698100194849749);
void car_h_28(double *state, double *unused, double *out_2575550862452957823);
void car_H_28(double *state, double *unused, double *out_8089328371760176000);
void car_h_31(double *state, double *unused, double *out_1129550979608531408);
void car_H_31(double *state, double *unused, double *out_5775451664900658063);
void car_predict(double *in_x, double *in_P, double *in_Q, double dt);
void car_set_rotational_inertia(double x);
void car_set_center_to_front(double x);
void car_set_center_to_rear(double x);
void car_set_stiffness_front(double x);
void car_set_stiffness_rear(double x);
}