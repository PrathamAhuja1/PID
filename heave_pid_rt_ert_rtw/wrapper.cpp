#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "heave_pid_rt.h"

namespace py = pybind11;

PYBIND11_MODULE(heave_pid_rt_py, m)
{
    py::class_<heave_pid_rt>(m, "HeavePID")
        .def(py::init<>())

        // Initialize model
        .def("initialize", &heave_pid_rt::initialize)

        // Set model inputs
        .def(
            "set_inputs",
            [](heave_pid_rt &self,
               double depth_measured,
               double depth_goal)
            {
                self.rtU.depth_measured = depth_measured;
                self.rtU.depth_goal     = depth_goal;
            },
            py::arg("depth_measured"),
            py::arg("depth_goal")
        )

        // Step model (one base-rate step)
        .def("step", &heave_pid_rt::step)

        // Get thruster outputs
        .def(
            "get_outputs",
            [](heave_pid_rt &self)
            {
                return py::make_tuple(
                    self.rtY.FL,
                    self.rtY.FR,
                    self.rtY.RL,
                    self.rtY.RR
                );
            }
        )

        // Get simulation time
        .def(
            "get_time",
            [](heave_pid_rt &self)
            {
                return self.getRTM()->Timing.t[0];
            }
        )

        // Error handling (ERT-safe)
        .def(
            "has_error",
            [](heave_pid_rt &self)
            {
                return self.getRTM()->getErrorStatus() != nullptr;
            }
        )

        .def(
            "get_error_status",
            [](heave_pid_rt &self)
            {
                const char *err = self.getRTM()->getErrorStatus();
                return err ? std::string(err) : std::string();
            }
        );
}
